# Thiết lập Git Remote

Dự án sử dụng remote chính tên là `gitlab` thay vì `origin`. Vì vậy, sau khi clone project hoặc khi remote đang có tên mặc định là `origin`, cần đổi tên remote để thống nhất với quy trình làm việc của team.

---

### Đổi tên remote `origin` thành `gitlab`

Kiểm tra remote hiện tại:

```bash
git remote -v
```

Nếu remote đang có tên là `origin`, đổi tên thành `gitlab`:

```bash
git remote rename origin gitlab
```

Kiểm tra lại sau khi đổi tên:

```bash
git remote -v
```

---

### Thêm remote GitHub

Ngoài remote GitLab chính, có thể thêm remote GitHub để đồng bộ hoặc backup source code.

```bash
git remote add github https://github.com/Dyuedu071/su26_sep490_g70.git
```

Kiểm tra danh sách remote sau khi thêm:

```bash
git remote -v
```

Kết quả mong muốn sẽ có dạng:

```bash
gitlab  <gitlab-repository-url> (fetch)
gitlab  <gitlab-repository-url> (push)
github  https://github.com/Dyuedu071/su26_sep490_g70.git (fetch)
github  https://github.com/Dyuedu071/su26_sep490_g70.git (push)
```

---

### Lưu ý

* `gitlab` là remote chính dùng cho workflow hằng ngày.
* Khi pull hoặc push code theo quy trình team, sử dụng remote `gitlab`.
* Remote `github` chỉ dùng khi cần đồng bộ source code lên GitHub.

# Quy tắc sử dụng Git & Quy trình làm việc Git Workflow

Tài liệu này quy định cách team quản lý mã nguồn, đặt tên nhánh, viết commit và quy trình tạo Merge Request (MR) nhằm đảm bảo hệ thống CI/CD hoạt động chính xác, dễ review và tránh xung đột code.

---

## 1. Chiến lược phân nhánh Branching Strategy

Dự án áp dụng mô hình làm việc dựa trên **2 nhánh chính được bảo vệ Protected Branches**:

### `main`

`main` là nhánh **Production**.

Code trên nhánh này phải luôn ở trạng thái ổn định nhất. Mọi commit được merge vào `main` sẽ kích hoạt pipeline **Deploy** tự động lên server.

**Quy định:**

* Không ai được push trực tiếp vào nhánh `main`.
* Chỉ merge vào `main` thông qua Merge Request.
* Chỉ merge khi code đã được review và pipeline passed.

### `develop`

`develop` là nhánh **Integration/Staging**.

Đây là nơi hội hợp code của các thành viên trước khi đưa lên production. Khi code được merge vào `develop`, hệ thống CI/CD sẽ kích hoạt chuỗi kiểm tra **DevSecOps**, bao gồm:

* Semgrep
* Snyk
* Trivy

**Quy định:**

* Không push trực tiếp vào `develop`.
* Mọi thay đổi phải thông qua Merge Request.
* Pipeline phải passed trước khi merge.

---

## 2. Quy tắc đặt tên nhánh

Mọi thành viên khi code phải tạo nhánh mới từ nhánh `develop`.

Cú pháp bắt buộc:

```bash
<tên-thành-viên>/<loại>/<tên-nhánh-ngắn-gọn>
```

### Các loại nhánh

#### Feature branch

Dùng để phát triển tính năng mới.

```bash
<tên-thành-viên>/feature/<tên-tính-năng>
```

Ví dụ:

```bash
duy/feature/login-screen
```

#### Bugfix branch

Dùng để sửa lỗi trong quá trình phát triển.

```bash
<tên-thành-viên>/bugfix/<tên-lỗi>
```

Ví dụ:

```bash
duy/bugfix/fix-null-pointer-order
```

#### Hotfix branch

Dùng để sửa lỗi khẩn cấp trực tiếp liên quan đến production trên nhánh `main`.

```bash
<tên-thành-viên>/hotfix/<tên-lỗi>
```

Ví dụ:

```bash
duy/hotfix/crash-on-startup
```

---

## 3. Quy tắc viết Commit Message

Việc viết commit đúng chuẩn là **bắt buộc** vì dự án sử dụng mô hình **Monorepo**.

GitLab CI/CD sẽ dựa vào sự thay đổi file để quyết định chạy pipeline cho:

* Frontend
* Backend
* Mobile
* Root config

### Cú pháp commit chuẩn

```bash
type(scope): <mô tả ngắn gọn>
```

Ví dụ:

```bash
feat(backend): add JWT authentication for admin
```

---

## 4. Danh sách `type`

| Type         | Ý nghĩa                                                               |
| ------------ | ----------------------------------------------------------------------- |
| `feat`     | Thêm tính năng mới                                                  |
| `fix`      | Sửa lỗi                                                               |
| `chore`    | Cập nhật cấu hình, build tool, thư viện, không sửa logic chính |
| `refactor` | Tối ưu hoặc sửa lại code nhưng không thay đổi tính năng      |
| `docs`     | Cập nhật tài liệu                                                   |
| `ci`       | Thay đổi cấu hình CI/CD                                             |

---

## 5. Danh sách `scope`

Scope dùng để xác định phạm vi ảnh hưởng của commit.

| Scope       | Ý nghĩa                                              |
| ----------- | ------------------------------------------------------ |
| `backend` | Dành cho Spring Boot, thư mục`ventourkid-backend` |
| `fe`      | Dành cho React, thư mục`ventourkid-fe`            |
| `mobile`  | Dành cho Flutter, thư mục`ventourkid-mobile`      |
| `root`    | Dành cho cấu hình ở thư mục gốc                 |

---

## 6. Ví dụ commit message

### Đúng

```bash
feat(backend): add JWT authentication for admin
fix(mobile): resolve crash when uploading avatar
chore(fe): update axios library to v1.6.0
ci(root): add trivy scan to develop branch
docs(root): update README setup guide
```

### Sai

```bash
fix bug login
feat: add new screen
update code
done task
```

Lý do sai:

* Thiếu `type`.
* Thiếu `scope`.
* Mô tả quá chung chung.
* Không xác định được thay đổi thuộc backend, frontend hay mobile.

---

## 7. Quy trình làm việc chuẩn Daily Workflow

Lưu ý: Dự án đang sử dụng remote tên là `gitlab` thay vì `origin`.

Kiểm tra remote hiện tại:

```bash
git remote -v
```

---

### Bước 1: Cập nhật code mới nhất từ `develop`

Luôn bắt đầu ngày làm việc bằng việc kéo code mới nhất từ nhánh `develop`.

```bash
git checkout develop
git pull gitlab develop
```

---

### Bước 2: Tạo nhánh làm việc mới

Tạo nhánh mới từ `develop`.

```bash
git checkout -b <tên-thành-viên>/feature/<tên-tính-năng>
```

Ví dụ:

```bash
git checkout -b duy/feature/login-screen
```

Nếu là sửa lỗi:

```bash
git checkout -b duy/bugfix/fix-login-validation
```

Nếu là hotfix:

```bash
git checkout main
git pull gitlab main
git checkout -b duy/hotfix/crash-on-startup
```

---

### Bước 3: Thực hiện code và commit thường xuyên

Trong quá trình code, nên commit các thay đổi nhỏ và có ý nghĩa.

Không nên gom code của 2-3 ngày vào một commit quá lớn vì sẽ gây khó khăn khi review và debug.

Kiểm tra file thay đổi:

```bash
git status
```

Thêm file vào staging area:

```bash
git add .
```

Commit code:

```bash
git commit -m "feat(fe): implement login UI components"
```

Ví dụ khác:

```bash
git commit -m "fix(backend): validate duplicate email when registering"
git commit -m "chore(mobile): update flutter dependencies"
git commit -m "docs(root): update git workflow document"
```

---

### Bước 4: Cập nhật lại từ `develop` trước khi đẩy code

Trước khi push code lên GitLab, cần cập nhật lại nhánh cá nhân với code mới nhất từ `develop` để tránh conflict.

```bash
git fetch gitlab
git rebase gitlab/develop
```

Nếu có conflict trong quá trình rebase:

1. Mở file bị conflict và sửa lại code.
2. Sau khi sửa xong, chạy:

```bash
git add .
git rebase --continue
```

Nếu muốn hủy rebase:

```bash
git rebase --abort
```

---

### Bước 5: Đẩy code lên GitLab

Đẩy nhánh cá nhân lên GitLab.

```bash
git push gitlab <tên-thành-viên>/feature/<tên-tính-năng>
```

Ví dụ:

```bash
git push gitlab duy/feature/login-screen
```

Nếu là lần đầu push nhánh và muốn set upstream:

```bash
git push -u gitlab duy/feature/login-screen
```

Sau lần đầu tiên, các lần sau có thể dùng:

```bash
git push
```

Nếu đã rebase và Git yêu cầu force push, dùng:

```bash
git push --force-with-lease
```

Không dùng `git push --force` nếu không thật sự cần thiết.

---

## 8. Quy tắc tạo Merge Request MR

Khi tính năng đã hoàn thiện trên nhánh cá nhân, cần tạo một Merge Request để đưa code vào nhánh chung `develop`.

---

### Bước 1: Tạo Merge Request trên GitLab

Trên GitLab, tạo MR với thông tin:

* **Source branch:** nhánh cá nhân của bạn
  Ví dụ: `duy/feature/login-screen`
* **Target branch:** `develop`

Ví dụ:

```text
Source: duy/feature/login-screen
Target: develop
```

---

### Bước 2: Đặt tiêu đề MR rõ ràng

Tiêu đề MR nên ngắn gọn, thể hiện đúng nội dung thay đổi.

Ví dụ:

```text
feat(fe): implement login screen
```

Hoặc:

```text
fix(backend): resolve duplicate email validation
```

---

### Bước 3: Mô tả nội dung MR

Trong phần description của MR, cần ghi rõ:

```md
## Nội dung thay đổi

- Thêm giao diện login
- Validate email và password
- Gọi API đăng nhập từ backend

## Loại thay đổi

- [x] Feature
- [ ] Bugfix
- [ ] Hotfix
- [ ] Refactor
- [ ] Docs
- [ ] CI/CD

## Checklist

- [ ] Đã tự test local
- [ ] Đã pull/rebase từ develop mới nhất
- [ ] Không còn conflict
- [ ] Commit message đúng format
- [ ] Pipeline passed
```

---

### Bước 4: Self-review trước khi assign người khác

Trước khi assign người khác review, người tạo MR phải tự kiểm tra lại trong tab **Changes** trên GitLab.

Cần kiểm tra:

* Có file thừa không.
* Có console log/debug code không.
* Có hard-code dữ liệu nhạy cảm không.
* Có sửa nhầm file không liên quan không.
* Code có đúng scope của task không.

---

### Bước 5: Theo dõi pipeline CI/CD

Sau khi tạo MR, GitLab sẽ chạy pipeline kiểm tra.

Cần đảm bảo pipeline có trạng thái:

```text
Passed
```

Nếu pipeline failed do lỗi từ Semgrep, Snyk hoặc Trivy, người tạo MR phải:

1. Đọc log lỗi.
2. Sửa code trên nhánh cá nhân.
3. Commit lại.
4. Push lại nhánh cá nhân.

Ví dụ:

```bash
git add .
git commit -m "fix(backend): resolve semgrep security warning"
git push
```

---

### Bước 6: Code Review

Sau khi self-review và pipeline passed, assign ít nhất 1 thành viên khác để review code.

Người review có thể là:

* Senior
* Team Lead
* Thành viên khác trong team được phân công

Người tạo MR cần phản hồi comment review nếu có yêu cầu chỉnh sửa.

---

### Bước 7: Merge MR

Chỉ người review hoặc người được cấp quyền mới được nhấn nút **Merge**.

Chỉ merge khi đạt đủ điều kiện:

* Code đã được review.
* Pipeline passed.
* Không còn conflict.
* Không còn comment yêu cầu sửa.
* MR đúng target branch.

Khi merge, cần tick chọn:

```text
Delete source branch
```

Mục đích là tự động xóa nhánh cá nhân sau khi merge để repository gọn gàng hơn.

---

## 9. Quy trình sau khi MR được merge

Sau khi MR đã được merge vào `develop`, thành viên cần cập nhật lại local.

```bash
git checkout develop
git pull gitlab develop
```

Nếu nhánh cá nhân đã được xóa trên GitLab, có thể xóa nhánh local:

```bash
git branch -d <tên-nhánh>
```

Ví dụ:

```bash
git branch -d duy/feature/login-screen
```

Dọn các branch remote đã bị xóa:

```bash
git fetch gitlab --prune
```

---

## 10. Quy trình hotfix

Hotfix chỉ dùng khi có lỗi khẩn cấp trên production.

### Bước 1: Tạo nhánh hotfix từ `main`

```bash
git checkout main
git pull gitlab main
git checkout -b <tên-thành-viên>/hotfix/<tên-lỗi>
```

Ví dụ:

```bash
git checkout -b duy/hotfix/crash-on-startup
```

### Bước 2: Sửa lỗi và commit

```bash
git add .
git commit -m "fix(backend): resolve crash on startup"
```

### Bước 3: Push nhánh hotfix

```bash
git push -u gitlab duy/hotfix/crash-on-startup
```

### Bước 4: Tạo MR vào `main`

```text
Source: duy/hotfix/crash-on-startup
Target: main
```

Sau khi hotfix được merge vào `main`, cần tạo thêm MR hoặc merge ngược thay đổi từ `main` về `develop` để tránh mất code sửa lỗi.

```bash
git checkout develop
git pull gitlab develop
git merge gitlab/main
git push gitlab develop
```

---

## 11. Một số quy tắc quan trọng

* Không push trực tiếp vào `main`.
* Không push trực tiếp vào `develop`.
* Luôn tạo nhánh mới từ `develop` khi làm feature hoặc bugfix.
* Luôn tạo nhánh hotfix từ `main`.
* Commit message phải đúng format `type(scope): message`.
* Không commit file `.env`, password, token, private key.
* Không commit file build, cache, log không cần thiết.
* Trước khi push, luôn `fetch` và `rebase` với `develop`.
* Trước khi tạo MR, phải tự review code.
* Pipeline phải passed trước khi merge.
* Sau khi merge, nên xóa source branch.
* Không gom quá nhiều thay đổi không liên quan vào cùng một MR.

---

## 12. Tóm tắt lệnh thường dùng

### Cập nhật `develop`

```bash
git checkout develop
git pull gitlab develop
```

### Tạo nhánh feature

```bash
git checkout -b duy/feature/login-screen
```

### Commit code

```bash
git add .
git commit -m "feat(fe): implement login UI components"
```

### Rebase với `develop`

```bash
git fetch gitlab
git rebase gitlab/develop
```

### Push nhánh

```bash
git push -u gitlab duy/feature/login-screen
```

### Xóa nhánh local sau khi merge

```bash
git branch -d duy/feature/login-screen
```

### Dọn remote branch đã bị xóa

```bash
git fetch gitlab --prune
```
