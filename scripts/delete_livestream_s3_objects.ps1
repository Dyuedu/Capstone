# DEPRECATED — dùng scripts/supabase_delete_livestream_s3.sql trên Supabase SQL Editor.
# File livestream nằm trên AWS S3; script SQL sẽ thử Supabase Storage và in s3_uri để xóa trên AWS Console.
#
# Nếu vẫn cần AWS CLI (local):
#   aws s3 rm "s3://ventourkid-dev/recordings/.../file.mp4"

Write-Host "Deprecated. Chay scripts/supabase_delete_livestream_s3.sql tren Supabase SQL Editor." -ForegroundColor Yellow
exit 1
