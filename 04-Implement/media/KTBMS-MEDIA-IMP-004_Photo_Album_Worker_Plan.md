# Photo Album Face Tagging Plan - Spring Boot + Python Worker + MobileFaceNet 192D

## 1. Muc tieu

Tai lieu nay lap ke hoach trien khai tinh nang phan loai/tag anh hoc sinh theo khuon mat, dung **lai du lieu embedding 192D da sinh tu mobile**.

Muc tieu nghiep vu:

- Giao vien/admin upload anh hoc sinh hoac anh tap the.
- Server tu detect tat ca khuon mat trong anh.
- Server sinh embedding **MobileFaceNet 192D** cho tung khuon mat.
- Server match voi gallery embedding 192D da co cua hoc sinh.
- Anh duoc tag voi cac hoc sinh xuat hien trong anh.
- Chi phu huynh co con trong anh moi xem duoc anh.

Ranh gioi quan trong:

- Khong dung InsightFace 512D trong phase nay.
- Khong tao lai gallery 512D.
- Khong match cheo giua model khac nhau.
- Enrollment va matching phai cung model/preprocessing: **MobileFaceNet 192D**.

## 2. Ly do chon phuong an nay

Hien tai mobile dang co pipeline:

```text
Flutter camera
-> ML Kit detect face
-> crop face
-> resize 112x112
-> normalize pixel / 127.5 - 1.0
-> mobilefacenet.tflite
-> embedding 192D
-> L2 normalize
-> gui vector len Spring Boot
-> luu pgvector vector(192)
```

Do do, neu server xu ly anh tap the cung sinh ra embedding 192D bang **cung MobileFaceNet**, server co the match truc tiep voi du lieu da co:

```text
Anh tap the
-> detect tung mat
-> crop tung mat
-> MobileFaceNet 192D
-> match voi DB vector(192)
```

Neu dung InsightFace/CompreFace/FaceNet khac model thi khong dung truc tiep duoc gallery 192D hien tai.

## 3. Kien truc tong the

```text
Mobile/Web
  -> upload anh

Spring Boot API
  -> validate request
  -> luu anh goc vao object storage
  -> tao record photos status=PROCESSING
  -> tao job PHOTO_FACE_TAGGING

Python AI Worker
  -> lay job
  -> tai anh goc
  -> detect tat ca khuon mat
  -> crop tung mat
  -> chay MobileFaceNet 192D
  -> gui ket qua faces + embeddings ve Spring Boot

Spring Boot API
  -> match tung embedding bang pgvector
  -> tao photo_faces
  -> tao photo_student_tags
  -> tao photo_visible_accounts cho phu huynh
  -> cap nhat photos status READY / NEED_REVIEW

Parent App/Web
  -> goi API danh sach anh
  -> chi thay anh trong photo_visible_accounts
```

## 4. Thanh phan cong nghe

### 4.1 Spring Boot

Vai tro:

- Upload API.
- Quan ly metadata anh.
- Quan ly job.
- Quan ly match pgvector.
- Quan ly phan quyen phu huynh.
- API review tag.
- API phu huynh xem anh.

Khong nen de Spring Boot chay inference model trong phase dau, de tranh lam nang API process.

### 4.2 Python Worker

Vai tro:

- Xu ly anh nang.
- Detect nhieu khuon mat.
- Preprocess/crop.
- Chay MobileFaceNet 192D.
- Gui embedding ve backend.

Thu vien de xuat:

```text
opencv-python
numpy
requests
tensorflow
mediapipe==0.10.21
```

Face detection server-side trong MVP hien tai:

1. MediaPipe Face Detection.
2. Align crop theo eye keypoints.
3. Neu muon nang tiep co the doi sang RetinaFace/YOLO face detector.

Phase MVP co the dung detector de cai dat nhanh truoc, sau do calibrate lai bang anh that.

### 4.3 PostgreSQL + pgvector

Dung de:

- Luu gallery embedding hoc sinh `vector(192)`.
- Match embedding khuon mat trong anh tap the voi gallery.
- Luu ket qua face tags.

### 4.4 Object Storage

Khuyen nghi dung MinIO hoac S3-compatible storage.

Khong nen luu file anh vao PostgreSQL.

Vi du storage key:

```text
photos/original/2026/06/{photo_id}.jpg
photos/faces/2026/06/{photo_id}/{face_id}.jpg
```

Anh goc chi luu mot ban. Viec anh thuoc album cua ai duoc quyet dinh bang database, khong copy file vao nhieu folder.

### 4.5 Queue/Job

Phase dau co the dung DB polling:

```text
photo_jobs.status = PENDING
worker poll moi 2-5 giay
```

Sau do co the nang cap:

- Redis Stream.
- RabbitMQ.
- Kafka.

Voi he thong hien tai da co Redis, co the dung Redis Stream sau khi flow DB polling on dinh.

## 5. Data model de xuat

### 5.1 Student face gallery

Phase test hien tai co:

```text
face_test_subjects
face_test_samples vector(192)
```

Khi production hoa nen doi sang ten domain that:

```sql
CREATE TABLE student_face_profiles (
    id UUID PRIMARY KEY,
    student_id UUID NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    embedding_dim INT NOT NULL,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE TABLE student_face_embeddings (
    id UUID PRIMARY KEY,
    profile_id UUID NOT NULL REFERENCES student_face_profiles(id) ON DELETE CASCADE,
    student_id UUID NOT NULL,
    sample_label VARCHAR(100),
    source VARCHAR(100) NOT NULL,
    quality_score DOUBLE PRECISION,
    embedding vector(192) NOT NULL,
    captured_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    CONSTRAINT ck_student_face_embeddings_dim CHECK (embedding_dim = 192)
);

CREATE INDEX idx_student_face_embeddings_hnsw
    ON student_face_embeddings
    USING hnsw (embedding vector_cosine_ops);
```

Ghi chu: SQL tren la phac thao. Can chinh lai FK theo entity hoc sinh thuc te trong project.

### 5.2 Photos

```sql
CREATE TABLE photos (
    id UUID PRIMARY KEY,
    storage_key VARCHAR(500) NOT NULL,
    original_file_name VARCHAR(255),
    content_type VARCHAR(100),
    uploaded_by_account_id UUID,
    status VARCHAR(50) NOT NULL,
    taken_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL
);
```

Status de xuat:

```text
PROCESSING
READY
NEED_REVIEW
FAILED
```

### 5.3 Detected faces in photos

```sql
CREATE TABLE photo_faces (
    id UUID PRIMARY KEY,
    photo_id UUID NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
    face_crop_key VARCHAR(500),
    bbox_left DOUBLE PRECISION NOT NULL,
    bbox_top DOUBLE PRECISION NOT NULL,
    bbox_right DOUBLE PRECISION NOT NULL,
    bbox_bottom DOUBLE PRECISION NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    embedding_dim INT NOT NULL,
    embedding vector(192) NOT NULL,
    quality_score DOUBLE PRECISION,
    matched_student_id UUID,
    match_score DOUBLE PRECISION,
    match_distance DOUBLE PRECISION,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    CONSTRAINT ck_photo_faces_embedding_dim CHECK (embedding_dim = 192)
);

CREATE INDEX idx_photo_faces_photo_id ON photo_faces(photo_id);
```

Face status:

```text
MATCHED
LOW_CONFIDENCE
UNKNOWN
REJECTED
```

### 5.4 Photo tags

```sql
CREATE TABLE photo_student_tags (
    id UUID PRIMARY KEY,
    photo_id UUID NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
    photo_face_id UUID REFERENCES photo_faces(id) ON DELETE SET NULL,
    student_id UUID NOT NULL,
    tag_source VARCHAR(50) NOT NULL,
    confidence_score DOUBLE PRECISION,
    reviewed_by_account_id UUID,
    reviewed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL
);
```

`tag_source`:

```text
AI_AUTO
AI_REVIEWED
MANUAL
```

### 5.5 Parent visibility

```sql
CREATE TABLE photo_visible_accounts (
    photo_id UUID NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
    account_id UUID NOT NULL,
    student_id UUID NOT NULL,
    reason VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    PRIMARY KEY (photo_id, account_id, student_id)
);
```

Phu huynh xem anh qua bang nay, khong xem truc tiep theo folder storage.

## 6. API Spring Boot de xuat

### 6.1 Upload photo

```http
POST /api/v1/photos
Content-Type: multipart/form-data
```

Form:

```text
file=<image>
takenAt=2026-06-18T10:00:00Z
albumId=<optional>
```

Response:

```json
{
  "id": "photo-uuid",
  "status": "PROCESSING"
}
```

### 6.2 Worker lay job

Phase DB polling:

```http
POST /internal/photo-jobs/claim
```

Response:

```json
{
  "jobId": "job-uuid",
  "photoId": "photo-uuid",
  "storageKey": "photos/original/2026/06/photo-uuid.jpg"
}
```

### 6.3 Worker gui ket qua faces

```http
POST /internal/photo-jobs/{jobId}/faces
Content-Type: application/json
```

Request:

```json
{
  "photoId": "photo-uuid",
  "modelName": "mobilefacenet",
  "modelVersion": "2026-06-17",
  "embeddingDim": 192,
  "faces": [
    {
      "bbox": [120.5, 80.2, 210.1, 190.4],
      "faceCropKey": "photos/faces/2026/06/photo-uuid/face-1.jpg",
      "qualityScore": 0.91,
      "embedding": [0.01, -0.02, 0.03]
    }
  ]
}
```

Spring Boot xu ly:

1. Validate model/dim.
2. Match tung embedding voi `student_face_embeddings`.
3. Tao `photo_faces`.
4. Tao `photo_student_tags` neu score cao.
5. Tao `photo_visible_accounts` cho phu huynh cua hoc sinh duoc tag.
6. Set photo status.

### 6.4 Admin review

```http
GET /api/v1/photos/review?status=NEED_REVIEW
POST /api/v1/photos/{photoId}/faces/{faceId}/confirm-tag
POST /api/v1/photos/{photoId}/faces/{faceId}/reject
```

### 6.5 Parent photo feed

```http
GET /api/v1/parent/photos
```

Query chi tra anh ma current parent co trong `photo_visible_accounts`.

## 7. Matching voi pgvector

Native SQL de tim hoc sinh gan nhat:

```sql
SELECT
    sfe.student_id,
    sfe.id AS sample_id,
    sfe.embedding <=> CAST(:embedding AS vector) AS distance,
    1 - (sfe.embedding <=> CAST(:embedding AS vector)) AS score
FROM student_face_embeddings sfe
WHERE sfe.model_name = :modelName
  AND sfe.model_version = :modelVersion
ORDER BY sfe.embedding <=> CAST(:embedding AS vector)
LIMIT :topK;
```

Threshold de xuat ban dau:

```text
score >= 0.85       MATCHED, co the auto tag neu subject du sample va khong ambiguous
0.70 <= score < 0.85 LOW_CONFIDENCE, can admin review
score < 0.70        UNKNOWN
```

Can calibrate lai bang anh that cua truong.

## 8. Python worker chi tiet

### 8.1 Thu muc de xuat

```text
05-Development/photo-ai-worker/
  app/
    main.py
    config.py
    api_client.py
    storage_client.py
    face_detector.py
    mobilefacenet_embedder.py
    image_preprocess.py
  models/
    mobilefacenet.tflite
  requirements.txt
  Dockerfile
```

### 8.2 requirements.txt

```text
opencv-python
numpy
requests
tensorflow
mediapipe==0.10.21
```

### 8.3 Embedder pseudo-code

```python
import cv2
import numpy as np
import tensorflow as tf

class MobileFaceNetEmbedder:
    def __init__(self, model_path: str):
        self.interpreter = tf.lite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

    def embed(self, face_crop_bgr):
        rgb = cv2.cvtColor(face_crop_bgr, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(rgb, (112, 112), interpolation=cv2.INTER_LINEAR)
        x = resized.astype(np.float32) / 127.5 - 1.0
        x = np.expand_dims(x, axis=0)

        self.interpreter.set_tensor(self.input_details[0]["index"], x)
        self.interpreter.invoke()

        embedding = self.interpreter.get_tensor(self.output_details[0]["index"])[0]
        norm = np.linalg.norm(embedding)
        if norm == 0 or np.isnan(norm):
            raise ValueError("Invalid embedding norm")
        embedding = embedding / norm
        return embedding.astype(float).tolist()
```

### 8.4 Preprocessing phai giong mobile

Mobile hien tai:

```text
crop face bounding box + margin
resize 112x112
pixel / 127.5 - 1.0
L2-normalize embedding
```

Server worker phai lam giong nhat co the:

- Dung RGB dung thu tu, khong de BGR lot vao model.
- Margin crop tuong duong mobile.
- Interpolation resize tuong duong.
- Normalize dung `pixel / 127.5 - 1.0`.
- L2-normalize output.

Neu preprocessing khac, score match voi vector mobile se giam.

## 9. Luu y ve anh nhom

Anh nhom co cac van de:

- Mat nho hon anh enrollment.
- Mat bi nghieng.
- Anh mo/nhieu anh sang nguoc.
- Hoc sinh che mat nhau.
- Nhieu hoc sinh co net giong nhau.

Can co review flow, khong nen auto public tat ca match ngay tu dau.

De tranh leak anh:

```text
MATCHED score cao -> co the cho xem
LOW_CONFIDENCE -> admin review truoc khi cho xem
UNKNOWN -> khong tag phu huynh nao
```

## 10. Bao mat va quyen rieng tu

Embedding khuon mat la du lieu sinh trac hoc nhay cam.

Production can:

- JWT va role-based access control.
- Consent cho viec xu ly anh/khuon mat hoc sinh.
- Audit log ai upload, ai review, ai xem anh.
- Retention policy cho anh va face crops.
- Ma hoa object storage hoac encrypted volume.
- Signed URL ngan han khi phu huynh xem anh.
- Khong expose storage key truc tiep.
- Khong public internal worker API.

## 11. Lo trinh trien khai

### Phase 1 - MVP local

1. Them MinIO/local storage.
2. Tao bang `photos`, `photo_jobs`, `photo_faces`, `photo_student_tags`, `photo_visible_accounts`.
3. Tao API upload anh.
4. Tao Python worker doc job bang DB polling.
5. Worker detect/crop face va sinh embedding 192D.
6. Worker gui embeddings ve Spring Boot.
7. Spring Boot match pgvector va tao tag.
8. Tao API parent photo feed.

### Phase 2 - Review va do chinh xac

1. Tao man admin review face tags.
2. Log score dung/sai.
3. Calibrate threshold.
4. Them UNKNOWN/LOW_CONFIDENCE workflow.

### Phase 3 - Production hardening

1. Doi DB polling sang Redis Stream/RabbitMQ.
2. Tach worker thanh Docker service.
3. Them retry/dead-letter job.
4. Them signed URL.
5. Them audit log.
6. Them retention policy.

## 12. Ket luan

Phuong an nay phu hop nhat neu muon dung lai du lieu mobile hien tai:

```text
Mobile enrollment sinh MobileFaceNet 192D
Server photo worker cung sinh MobileFaceNet 192D
pgvector match 192D
Spring Boot quan ly tag va quyen xem
```

Khong can enrollment lai, khong can doi sang InsightFace 512D trong phase dau. Diem kho nhat la dam bao server preprocessing giong mobile va calibrate threshold bang anh that.

## 13. MVP da trien khai trong repo

### 13.1 Backend Spring Boot

Da them package:

```text
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/photoalbumtest/
  config/
    PhotoAlbumTestProperties.java
  controller/
    PhotoAlbumTestController.java
  dto/
    PhotoTestUploadResponse.java
    PhotoTestJobClaimResponse.java
    PhotoTestJobClaimBatchResponse.java
    PhotoTestFaceResultRequest.java
    PhotoTestJobFacesRequest.java
    PhotoTestFaceProcessResponse.java
    PhotoTestJobFacesResponse.java
    PhotoTestSummaryResponse.java
  service/
    PhotoAlbumTestService.java
```

Da them migration:

```text
05-Development/ventourkid-api/src/main/resources/db/migration/V6__photo_album_mobilefacenet_test.sql
```

Migration V6 tao:

```text
photo_test_photos
photo_test_jobs
photo_test_faces
photo_test_subject_tags
photo_test_visible_accounts
```

MVP hien tai dung gallery test:

```text
face_test_subjects
face_test_samples vector(192)
```

Tuc la `photo_test_faces` se match voi du lieu da enroll tu mobile face-test hien tai.

### 13.2 Backend config

`application.yml` da co:

```yaml
photo-album-test:
  enabled: ${PHOTO_ALBUM_TEST_ENABLED:true}
  storage:
    root-path: ${PHOTO_ALBUM_STORAGE_ROOT:./data/photo-album-test}
    original-prefix: ${PHOTO_ALBUM_ORIGINAL_PREFIX:photos/original}
    face-prefix: ${PHOTO_ALBUM_FACE_PREFIX:photos/faces}
  worker:
    internal-token: ${PHOTO_ALBUM_WORKER_TOKEN:local-photo-worker-token}
    claim-limit: ${PHOTO_ALBUM_WORKER_CLAIM_LIMIT:1}
    lock-seconds: ${PHOTO_ALBUM_WORKER_LOCK_SECONDS:60}
  matching:
    auto-tag-threshold: ${PHOTO_ALBUM_AUTO_TAG_THRESHOLD:0.85}
    review-threshold: ${PHOTO_ALBUM_REVIEW_THRESHOLD:0.70}
    top-k: ${PHOTO_ALBUM_MATCH_TOP_K:5}
    min-samples-for-auto-tag: ${PHOTO_ALBUM_MIN_SAMPLES_FOR_AUTO_TAG:5}
```

### 13.3 Backend API da co

Upload anh:

```http
POST /api/v1/photo-test/photos
Content-Type: multipart/form-data
```

List anh test:

```http
GET /api/v1/photo-test/photos
```

Worker claim job:

```http
POST /internal/photo-test/jobs/claim
X-Photo-Worker-Token: local-photo-worker-token
```

Worker submit faces:

```http
POST /internal/photo-test/jobs/{jobId}/faces
X-Photo-Worker-Token: local-photo-worker-token
Content-Type: application/json
```

Internal worker endpoints van duoc permit trong `SecurityConfig` de test local, nhung van bat buoc co header `X-Photo-Worker-Token` dung config.

### 13.4 Python worker da co

Da them:

```text
05-Development/photo-ai-worker/
  app/
    main.py
    config.py
    api_client.py
    face_detector.py
    image_preprocess.py
    mobilefacenet_embedder.py
  requirements.txt
  .env.example
  README.md
```

Worker MVP hien tai:

- Poll job tu Spring Boot.
- Doc anh bang local path backend tra ve.
- Detect mat bang MediaPipe Face Detection (`mediapipe==0.10.21`).
- Align crop theo 2 mat neu MediaPipe tra ve eye keypoints.
- Fallback ve crop margin giong mobile neu thieu keypoints.
- Chay `mobilefacenet.tflite`.
- Sinh embedding 192D.
- L2-normalize.
- Submit faces ve Spring Boot.
- Spring Boot match voi `face_test_samples` bang pgvector top-k.
- Chi auto-tag khi `score >= 0.85`, subject co it nhat 5 samples, va top-k khong ambiguous.
- `0.70 <= score < 0.85`, subject thieu sample, hoac candidate gan nhau se vao `LOW_CONFIDENCE`/`NEED_REVIEW`.

### 13.5 Lenh chay MVP local

Chay backend:

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\ventourkid-api
.\mvnw.cmd spring-boot:run
```

Upload anh test bang PowerShell:

```powershell
$photoPath = "D:\path\to\group-photo.jpg"
Invoke-RestMethod `
  -Uri "http://localhost:8080/api/v1/photo-test/photos" `
  -Method Post `
  -Form @{ file = Get-Item $photoPath }
```

Chay worker:

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\photo-ai-worker
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

$env:API_BASE_URL="http://localhost:8080"
$env:PHOTO_WORKER_TOKEN="local-photo-worker-token"
$env:MODEL_PATH="../ventourkid-mobile/assets/models/mobilefacenet.tflite"
$env:RUN_ONCE="true"
python -m app.main
```

Neu dang dung Command Prompt thay vi PowerShell:

```bat
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\photo-ai-worker
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt

set API_BASE_URL=http://localhost:8080
set PHOTO_WORKER_TOKEN=local-photo-worker-token
set MODEL_PATH=../ventourkid-mobile/assets/models/mobilefacenet.tflite
set RUN_ONCE=true
python -m app.main
```

Kiem tra ket qua:

```powershell
Invoke-RestMethod -Uri "http://localhost:8080/api/v1/photo-test/photos"
```

### 13.6 Man hinh web test detect

Repo da co man web public de upload anh va xem ket qua worker:

- URL local: `http://localhost:5173/photo-test`
- API upload: `POST /api/v1/photo-test/photos`
- API list: `GET /api/v1/photo-test/photos`
- API detail: `GET /api/v1/photo-test/photos/{photoId}`

Flow:

1. Web upload anh len Spring Boot.
2. Spring Boot luu anh vao storage local va tao job `PHOTO_FACE_TAGGING`.
3. Python worker claim job, detect face, sinh embedding 192D.
4. Worker submit faces ve Spring Boot.
5. Web poll detail de hien status, so face, so matched, score tung face.

### 13.7 Chay toan bo bang Docker Compose

Can dam bao model ton tai tai:

```text
05-Development/ventourkid-mobile/assets/models/mobilefacenet.tflite
```

Build va chay tat ca service:

```powershell
docker-compose up --build
```

Neu dung Docker Compose V2:

```powershell
docker compose up --build
```

Service duoc tao:

- `postgres`: pgvector PostgreSQL.
- `redis`: Redis cho backend hien tai.
- `api`: Spring Boot API expose mac dinh tai `http://localhost:18080` de tranh dung port voi backend local.
- `photo-ai-worker`: Python worker doc job tu API.
- `web`: React/nginx tai `http://localhost:5173/photo-test`, proxy noi bo `/api` sang container `api:8080`.

Neu muon expose API Docker dung port `8080`, chay:

```powershell
$env:API_PORT="8080"
docker-compose up --build
```

API va worker dung chung Docker volume:

```text
ventourkid_photo_album_data -> /app/data/photo-album-test
```

Vi vay `localPath` backend tra ve co the duoc worker doc truc tiep trong container.

### 13.8 Gioi han cua MVP

MVP nay chua phai production:

- Chua co MinIO/S3.
- Chua co Redis Stream/RabbitMQ.
- Chua co parent-child domain that nen chua tu sinh `photo_test_visible_accounts`.
- Chua co UI review tag.
- MediaPipe detector tot hon Haar nhung van co the miss mat qua nho, qua nghieng, bi che, hoac anh mo.
- Worker doc local path nen can cung filesystem voi backend khi test local.

Buoc tiep theo nen lam:

1. Them quan he hoc sinh-phu huynh that.
2. Sinh `photo_test_visible_accounts` tu tag hoc sinh.
3. Doi local storage sang MinIO.
4. Calibrate lai threshold bang tap anh that cua lop.
5. Lam man review tag tren web/admin.
