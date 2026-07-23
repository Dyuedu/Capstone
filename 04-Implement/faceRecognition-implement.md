# Face Recognition Implementation - Dual Embedding

## 1. Quyet dinh kien truc

Nhanh test cong nghe nay dung 2 khong gian vector rieng:

- Mobile/App attendance: Flutter + ML Kit + TFLite MobileFaceNet sinh embedding 192D.
- Server/Photo/CCTV: Python worker + InsightFace `buffalo_l` sinh embedding 512D.
- Backend: Spring Boot luu/match bang PostgreSQL + pgvector.

Khong so sanh truc tiep 192D voi 512D. Hai vector nay den tu hai model khac nhau nen khong cung embedding space.

## 2. Nguon cong nghe da kiem tra

- InsightFace Python package dung ONNXRuntime tu ban `>=0.2`, co `FaceAnalysis` de detect + recognition.
- Model pack `buffalo_l` gom SCRFD-10GF detection va ResNet50@WebFace600K recognition, model-size khoang 326MB, auto-download.
- InsightFace pretrained models duoc ghi ro la non-commercial research only. Neu production/commercial can review license hoac thay bang model duoc cap phep.
- ArcFace la huong recognition 512D pho bien, toi uu angular margin de tang kha nang phan tach identity.

Link tham khao:

- InsightFace Python package: https://github.com/deepinsight/insightface/tree/master/python-package
- InsightFace PyPI: https://pypi.org/project/insightface/
- ArcFace paper: https://arxiv.org/abs/1801.07698
- pgvector: https://github.com/pgvector/pgvector

## 3. Flow tong quat

### 3.1 Enrollment tu mobile

1. Flutter mo camera.
2. ML Kit detect 1 khuon mat.
3. Mobile validate:
   - chi co 1 face;
   - face du lon;
   - co landmark 2 mat;
   - yaw dung buoc scan;
   - roll khong qua nghieng.
4. Mobile align crop theo 2 mat.
5. Mobile sinh embedding MobileFaceNet 192D bang TFLite.
6. Mobile gui len Spring Boot:
   - embedding 192D;
   - crop anh da align, JPEG base64;
   - sample label;
   - quality score.
7. Spring Boot luu 192D vao `face_test_samples`.
8. Spring Boot luu crop anh vao local storage va tao job `face_test_server_sample_jobs`.
9. Python worker dung InsightFace doc crop anh, sinh 512D.
10. Worker submit 512D ve Spring Boot.
11. Spring Boot luu 512D vao `face_test_server_samples`.

Ket qua: mot hoc sinh/nhan vien co gallery 192D cho mobile va gallery 512D cho server.

### 3.2 Diem danh ca nhan tren app

1. Mobile detect + align + TFLite MobileFaceNet.
2. Mobile gui embedding 192D len `/api/v1/face-test/match`.
3. Server match voi `face_test_samples.embedding vector(192)`.

Server khong can chay AI nang cho flow hang ngay tren app.

### 3.3 Anh tap the / CCTV / upload web

1. Web upload anh len `/api/v1/photo-test/photos`.
2. Spring Boot luu anh va tao `photo_test_jobs`.
3. Python worker dung InsightFace detect tat ca khuon mat.
4. Worker lay `normed_embedding` 512D cua tung face.
5. Worker submit faces ve Spring Boot.
6. Spring Boot luu vao `photo_test_server_faces`.
7. Spring Boot match voi `face_test_server_samples.embedding vector(512)`.
8. Neu score du cao va khong ambiguous thi auto-tag, nguoc lai de `NEED_REVIEW`.

## 4. Database

### 4.1 Mobile gallery 192D

Da co:

```sql
face_test_subjects
face_test_samples.embedding vector(192)
```

Dung cho app attendance.

### 4.2 Server gallery 512D

Migration:

```text
05-Development/ventourkid-api/src/main/resources/db/migration/V7__insightface_server_embeddings.sql
```

Them:

```sql
face_test_server_samples.embedding vector(512)
face_test_server_sample_jobs
photo_test_server_faces.embedding vector(512)
photo_test_subject_tags.photo_server_face_id
```

`face_test_server_samples.mobile_sample_id` lien ket sample 512D voi sample 192D goc neu duoc tao tu mobile enrollment.

## 5. Backend Spring Boot

### 5.1 Public mobile APIs

```http
POST /api/v1/face-test/subjects/batch
POST /api/v1/face-test/match
GET  /api/v1/face-test/subjects
```

`subjects/batch` van nhan embedding 192D nhu cu, nhung moi sample co them optional:

```json
{
  "faceImageBase64": "/9j/4AAQSkZJRg..."
}
```

Neu co `faceImageBase64`, backend tao job de worker sinh 512D.

### 5.2 Internal worker APIs

```http
POST /api/v1/face-test/internal/server-sample-jobs/claim
X-Photo-Worker-Token: local-photo-worker-token
```

```http
POST /api/v1/face-test/internal/server-sample-jobs/{jobId}/embedding
X-Photo-Worker-Token: local-photo-worker-token
```

```http
POST /internal/photo-test/jobs/claim
X-Photo-Worker-Token: local-photo-worker-token
```

```http
POST /internal/photo-test/jobs/{jobId}/faces
X-Photo-Worker-Token: local-photo-worker-token
```

## 6. Config

`application.yml`:

```yaml
photo-album-test:
  server-model:
    model-name: ${PHOTO_ALBUM_SERVER_MODEL_NAME:insightface-buffalo-l}
    model-version: ${PHOTO_ALBUM_SERVER_MODEL_VERSION:2026-06-19}
    embedding-dim: ${PHOTO_ALBUM_SERVER_EMBEDDING_DIM:512}
  matching:
    auto-tag-threshold: ${PHOTO_ALBUM_AUTO_TAG_THRESHOLD:0.85}
    review-threshold: ${PHOTO_ALBUM_REVIEW_THRESHOLD:0.70}
    top-k: ${PHOTO_ALBUM_MATCH_TOP_K:5}
    min-samples-for-auto-tag: ${PHOTO_ALBUM_MIN_SAMPLES_FOR_AUTO_TAG:5}
```

`docker-compose.yml` truyen cho worker:

```yaml
INSIGHTFACE_MODEL_NAME: buffalo_l
INSIGHTFACE_DET_SIZE: 640
SERVER_MODEL_NAME: insightface-buffalo-l
SERVER_MODEL_VERSION: 2026-06-19
```

## 7. Python worker

Thu muc:

```text
05-Development/photo-ai-worker/
  app/
    main.py
    api_client.py
    config.py
    insightface_embedder.py
    image_preprocess.py
  requirements.txt
```

Worker lam 2 viec:

1. Claim server sample jobs de sinh gallery 512D tu crop anh mobile.
2. Claim photo jobs de detect/match anh tap the bang InsightFace 512D.

Dependencies chinh:

```text
opencv-python
numpy
requests
onnxruntime
insightface==1.0.1
```

Lan dau chay InsightFace se tai model pack `buffalo_l` ve cache `~/.insightface/models`. Trong Docker, lan dau build/run co the lau vi package va model lon.

## 8. Flutter mobile

Mobile van dung:

- ML Kit Face Detection.
- TFLite MobileFaceNet 192D.
- `assets/models/mobilefacenet.tflite`.

Enrollment da duoc nang:

- can toi thieu 5 samples;
- gom straight, left, right;
- bat buoc co landmark 2 mat;
- face phai du lon;
- embedding 192D duoc tao tu face crop da align;
- gui them aligned face crop base64 len backend.

File chinh:

```text
lib/features/face-test/services/face_alignment.dart
lib/features/face-test/services/face_detection_service.dart
lib/features/face-test/services/face_embedding_service.dart
lib/features/face-test/presentation/face_batch_enrollment_page.dart
```

## 9. Lenh chay

### 9.1 Docker

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid
docker-compose build api photo-ai-worker web
docker-compose up -d postgres redis api photo-ai-worker web
```

Web test:

```text
http://localhost:5173/photo-test
```

### 9.2 Backend local

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\ventourkid-api
mvn spring-boot:run
```

### 9.3 Worker local

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\photo-ai-worker
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m app.main
```

### 9.4 Mobile

```powershell
cd D:\FPTdocument\3.ky9\SEP490-G70\ventourkid\05-Development\ventourkid-mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://192.168.1.13:18080
```

## 10. Cac luu y production

- Khong goi day la "chinh xac tuyet doi". InsightFace 512D tot hon MobileFaceNet 192D cho anh tap the, nhung van can threshold va review.
- Can calibration bang anh that cua truong/lop.
- Nen luu nhieu samples moi nguoi, khong nen chi 1 vector.
- Anh crop la biometric data, can consent, encryption at rest, retention policy, audit log.
- Neu dung pretrained InsightFace cho commercial, can kiem tra license. Pretrained model cua InsightFace duoc ghi la non-commercial research only.
- Nen dua worker sang GPU/queue rieng neu xu ly CCTV nhieu.
- Nen them liveness/anti-spoofing cho enrollment va attendance production.
