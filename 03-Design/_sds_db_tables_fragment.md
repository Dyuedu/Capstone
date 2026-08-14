### 1.3.1 `account_roles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | account_id | Y | accounts.id |  | Y | Foreign key to accounts |
| 2 | role_id | Y | roles.id |  | Y | Foreign key to roles |
| 3 | assigned_at |  |  |  | Y | Assigned timestamp |

### 1.3.2 `accounts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | phone_number |  |  | Y |  | Phone Number |
| 3 | password_hash |  |  |  |  | Password hash |
| 4 | full_name |  |  |  |  | Full Name |
| 5 | status |  |  |  | Y | Status |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | username |  |  | Y |  | Username |
| 9 | email |  |  |  |  | Email |
| 10 | terms_accepted_at |  |  |  |  | Terms Accepted timestamp |
| 11 | terms_version |  |  |  |  | Terms Version |
| 12 | auth_provider |  |  |  | Y | Auth Provider |
| 13 | must_change_password |  |  |  | Y | Must Change Password |
| 14 | invitation_activated_at |  |  |  |  | Invitation Activated timestamp |

### 1.3.3 `activity_templates`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | detail |  |  |  |  | Detail |
| 4 | name |  |  |  | Y | Name |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | destination_id |  | destinations.id |  | Y | Foreign key to destinations |
| 8 | kind |  |  |  | Y | Kind |
| 9 | name_i18n |  |  |  |  | Name I18n |
| 10 | description_i18n |  |  |  |  | Description I18n |
| 11 | learning_objective_i18n |  |  |  |  | Learning Objective I18n |

### 1.3.4 `ai_conversation`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  |  | Foreign key to accounts |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | session_id |  |  | Y | Y | Session ID |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.5 `ai_knowledge_chunk`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | answer |  |  |  | Y | Answer |
| 3 | audience |  |  |  | Y | Audience |
| 4 | chunk_key |  |  | Y | Y | Chunk Key |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | enabled |  |  |  | Y | Enabled |
| 7 | placeholder |  |  |  | Y | Placeholder |
| 8 | question |  |  |  | Y | Question |
| 9 | section |  |  |  | Y | Section |
| 10 | sort_order |  |  |  | Y | Sort Order |
| 11 | source_ref |  |  |  |  | Source Ref |
| 12 | source_type |  |  |  | Y | Source Type |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | updated_by |  | accounts.id |  |  | Foreign key to accounts |
| 15 | embedding |  |  |  |  | Embedding |
| 16 | embedding_model |  |  |  |  | Embedding Model |
| 17 | embedding_content_hash |  |  |  |  | Embedding Content hash |
| 18 | document_metadata_id |  | document_metadata.id |  |  | Foreign key to document_metadata |

### 1.3.6 `ai_message`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | content |  |  |  | Y | Content |
| 3 | conversation_id |  | ai_conversation.id |  | Y | Foreign key to ai_conversation |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | grounded |  |  |  |  | Grounded |
| 6 | response_type |  |  |  |  | Response Type |
| 7 | role |  |  |  | Y | Role |

### 1.3.7 `attendance_records`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | session_id |  | attendance_sessions.id | Y | Y | Foreign key to attendance_sessions |
| 3 | student_id |  |  | Y | Y | Student ID |
| 4 | final_status |  |  |  | Y | Status |
| 5 | method |  |  |  | Y | Method |
| 6 | confidence |  |  |  |  | Confidence |
| 7 | source_match_log_id |  |  |  |  | Source Match Log ID |
| 8 | override_reason |  |  |  |  | Override Reason |
| 9 | overridden_by |  | accounts.id |  |  | Foreign key to accounts |
| 10 | overridden_at |  |  |  |  | Overridden timestamp |
| 11 | recorded_at |  |  |  |  | Recorded timestamp |
| 12 | created_at |  |  |  | Y | Created timestamp |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | checkpoint_id |  | operation_checkpoints.id | Y |  | Foreign key to operation_checkpoints |

### 1.3.8 `attendance_sessions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  |  | Y | Y | Tour ID |
| 3 | school_id |  |  |  |  | School ID |
| 4 | session_type |  |  |  | Y | Session Type |
| 5 | status |  |  |  | Y | Status |
| 6 | started_by |  | accounts.id |  | Y | Foreign key to accounts |
| 7 | closed_by |  | accounts.id |  |  | Foreign key to accounts |
| 8 | started_at |  |  |  | Y | Started timestamp |
| 9 | closed_at |  |  |  |  | Closed timestamp |
| 10 | summary |  |  |  |  | Summary |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | operation_checkpoint_id |  | operation_checkpoints.id | Y |  | Foreign key to operation_checkpoints |
| 14 | operation_vehicle_id |  | operation_vehicles.id | Y |  | Foreign key to operation_vehicles |
| 15 | operation_plan_item_id |  | operation_plan_items.id |  |  | Foreign key to operation_plan_items |
| 16 | session_name |  |  |  |  | Session Name |

### 1.3.9 `audit_logs`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | domain |  |  |  | Y | Domain |
| 3 | action |  |  |  | Y | Action |
| 4 | actor_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 5 | target_id |  |  |  |  | Target ID |
| 6 | target_type |  |  |  |  | Target Type |
| 7 | from_status |  |  |  |  | Status |
| 8 | to_status |  |  |  |  | Status |
| 9 | reason |  |  |  |  | Reason |
| 10 | payload |  |  |  |  | Payload |
| 11 | created_at |  |  |  | Y | Created timestamp |

### 1.3.10 `authorization_records`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | roster_student_id |  | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 4 | scope |  |  |  | Y | Scope |
| 5 | authorized |  |  |  | Y | Authorized |
| 6 | confirmation_channel |  |  |  | Y | Confirmation Channel |
| 7 | confirmation_note |  |  |  |  | Confirmation Note |
| 8 | reason |  |  |  |  | Reason |
| 9 | evidence_document_id |  |  |  |  | Evidence Document ID |
| 10 | confirmed_by |  |  |  |  | Confirmed By |
| 11 | confirmed_at |  |  |  | Y | Confirmed timestamp |
| 12 | superseded_at |  |  |  |  | Superseded timestamp |
| 13 | created_at |  |  |  | Y | Created timestamp |
| 14 | consent_proof |  |  |  | Y | Consent Proof |

### 1.3.11 `blog_posts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | author_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | author_name |  |  |  | Y | Author Name |
| 4 | category |  |  |  | Y | Category |
| 5 | content |  |  |  | Y | Content |
| 6 | cover_image_url |  |  |  |  | Cover Image URL |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | excerpt |  |  |  | Y | Excerpt |
| 9 | published_at |  |  |  |  | Published timestamp |
| 10 | slug |  |  | Y | Y | Slug |
| 11 | status |  |  |  | Y | Status |
| 12 | title |  |  |  | Y | Title |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | media |  |  |  | Y | Media |
| 15 | interactions |  |  |  | Y | Interactions |
| 16 | title_i18n |  |  |  |  | Title I18n |
| 17 | excerpt_i18n |  |  |  |  | Excerpt I18n |
| 18 | content_i18n |  |  |  |  | Content I18n |

### 1.3.12 `booking_roster_accompanying`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | school_id |  | schools.id |  | Y | Foreign key to schools |
| 3 | import_batch_id |  | roster_import_batches.id |  |  | Foreign key to roster_import_batches |
| 4 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 5 | row_number |  |  |  |  | Row Number |
| 6 | participant_role |  |  |  | Y | Participant Role |
| 7 | full_name_encrypted |  |  |  | Y | Full Name Encrypted |
| 8 | full_name_masked |  |  |  |  | Full Name Masked |
| 9 | phone_encrypted |  |  |  |  | Phone Encrypted |
| 10 | phone_masked |  |  |  |  | Phone Masked |
| 11 | phone_hash |  |  |  |  | Phone hash |
| 12 | accompanying_identity_hash |  |  | Y | Y | Accompanying Identity hash |
| 13 | assigned_class_name |  |  |  |  | Assigned Class Name |
| 14 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 15 | roster_status |  |  |  | Y | Status |
| 16 | account_provision_status |  |  |  | Y | Status |
| 17 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 18 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 19 | account_id |  | accounts.id |  |  | Foreign key to accounts |
| 20 | user_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 21 | created_at |  |  |  | Y | Created timestamp |
| 22 | updated_at |  |  |  | Y | Updated timestamp |
| 23 | email_encrypted |  |  |  |  | Email Encrypted |

### 1.3.13 `booking_roster_students`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | school_id |  | schools.id |  | Y | Foreign key to schools |
| 3 | import_batch_id |  | roster_import_batches.id |  | Y | Foreign key to roster_import_batches |
| 4 | row_number |  |  |  | Y | Row Number |
| 5 | full_name_encrypted |  |  |  | Y | Full Name Encrypted |
| 6 | full_name_masked |  |  |  |  | Full Name Masked |
| 7 | date_of_birth_encrypted |  |  |  |  | Date Of Birth Encrypted |
| 8 | gender |  |  |  |  | Gender |
| 9 | student_code_hash |  |  | Y |  | Student Code hash |
| 10 | roster_identity_hash |  |  | Y | Y | Roster Identity hash |
| 11 | class_name |  |  |  | Y | Class Name |
| 12 | normalized_class_name |  |  |  | Y | Normalized Class Name |
| 13 | parent_name_encrypted |  |  |  |  | Parent Name Encrypted |
| 14 | parent_phone_encrypted |  |  |  |  | Parent Phone Encrypted |
| 15 | parent_phone_masked |  |  |  |  | Parent Phone Masked |
| 16 | notes_encrypted |  |  |  |  | Notes Encrypted |
| 17 | roster_status |  |  |  | Y | Status |
| 18 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 19 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 20 | created_at |  |  |  | Y | Created timestamp |
| 21 | updated_at |  |  |  | Y | Updated timestamp |
| 22 | student_id |  |  | Y |  | Student ID |
| 23 | class_id |  |  |  |  | Class ID |
| 24 | profile_image_url |  |  |  |  | Profile Image URL |
| 25 | profile_image_document_metadata_id |  | document_metadata.id |  |  | Foreign key to document_metadata |
| 26 | profile_image_uploaded_at |  |  |  |  | Profile Image Uploaded timestamp |
| 27 | parent_phone_hash |  |  |  |  | Parent Phone hash |
| 28 | identity_number_hash |  |  |  |  | Identity Number hash |
| 29 | fallback_key_hash |  |  |  |  | Fallback Key hash |
| 30 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 31 | face_samples |  |  |  | Y | Face Samples |
| 32 | parent_email_encrypted |  |  |  |  | Parent Email Encrypted |

### 1.3.14 `booking_versions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | deposit_amount |  |  |  | Y | Deposit Amount |
| 4 | number_of_students |  |  |  | Y | Number Of Students |
| 5 | number_of_tour_guides |  |  |  |  | Number Of Tour Guides |
| 6 | number_of_trackers |  |  |  |  | Number Of Trackers |
| 7 | position_title |  |  |  |  | Position Title |
| 8 | price_per_student |  |  |  | Y | Price Per Student |
| 9 | representative_full_name |  |  |  |  | Representative Full Name |
| 10 | representative_gender |  |  |  |  | Representative Gender |
| 11 | status |  |  |  | Y | Status |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | version_no |  |  |  | Y | Version No |
| 14 | booking_id |  | bookings.id |  | Y | Foreign key to bookings |
| 15 | deposit_percent |  |  |  |  | Deposit Percent |
| 16 | number_of_vehicles |  |  |  | Y | Number Of Vehicles |
| 17 | other_info |  |  |  |  | Other Info |
| 18 | vehicle_type |  |  |  |  | Vehicle Type |
| 19 | decision_source |  |  |  |  | Decision Source |
| 20 | decision_note |  |  |  |  | Decision Note |
| 21 | decided_at |  |  |  |  | Decided timestamp |
| 22 | vehicles |  |  |  | Y | Vehicles |
| 23 | additional_items |  |  |  | Y | Additional Items |
| 24 | itinerary |  |  |  | Y | Itinerary |

### 1.3.15 `bookings`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | confirmed_by_profile_id |  |  |  |  | Confirmed By Profile ID |
| 3 | status |  |  |  | Y | Status |
| 4 | confirmed_at |  |  |  |  | Confirmed timestamp |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | desired_tour_date |  |  |  | Y | Desired Tour Date |
| 8 | expected_student_count |  |  |  | Y | Expected Student count |
| 9 | sales_staff_profile_id |  |  |  |  | Sales Staff Profile ID |
| 10 | school_representative_profile_id |  |  |  | Y | School Representative Profile ID |
| 11 | special_requirements |  |  |  |  | Special Requirements |
| 12 | target_grade |  |  |  |  | Target Grade |
| 13 | tour_package_id |  |  |  |  | Tour Package ID |
| 14 | version |  |  |  | Y | Version |
| 15 | academic_year |  |  |  |  | Academic Year |
| 16 | school_id |  |  |  |  | School ID |
| 17 | tour_request_id |  |  |  |  | Tour Request ID |
| 18 | channel |  |  |  | Y | Channel |

### 1.3.16 `contract_templates`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | content |  |  |  |  | Content |
| 3 | name |  |  | Y | Y | Name |
| 4 | version |  |  | Y | Y | Version |
| 5 | status |  |  |  | Y | Status |
| 6 | created_at |  |  |  |  | Created timestamp |
| 7 | updated_at |  |  |  |  | Updated timestamp |
| 8 | clauses |  |  |  | Y | Clauses |

### 1.3.17 `contracts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | status |  |  |  | Y | Status |
| 3 | signed_file_id |  |  |  |  | Signed File ID |
| 4 | signed_file_name |  |  |  |  | Signed File Name |
| 5 | signed_file_url |  |  |  |  | Signed File URL |
| 6 | signed_at |  |  |  |  | Signed timestamp |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | updated_at |  |  |  | Y | Updated timestamp |
| 9 | content |  |  |  |  | Content |
| 10 | rejection_reason |  |  |  |  | Rejection Reason |
| 11 | reviewed_at |  |  |  |  | Reviewed timestamp |
| 12 | reviewed_by_tour_manager_profile_id |  |  |  |  | Reviewed By Tour Manager Profile ID |
| 13 | signed_document_id |  |  |  |  | Signed Document ID |
| 14 | submitted_at |  |  |  |  | Submitted timestamp |
| 15 | booking_version_id |  | booking_versions.id | Y | Y | Foreign key to booking_versions |
| 16 | contract_template_id |  | contract_templates.id |  |  | Foreign key to contract_templates |
| 17 | template_version |  |  |  |  | Template Version |
| 18 | clauses |  |  |  |  | Clauses |
| 19 | variables |  |  |  |  | Variables |
| 20 | ocr_total_amount |  |  |  |  | Ocr Total Amount |
| 21 | ocr_deposit_amount |  |  |  |  | Ocr Deposit Amount |
| 22 | ocr_currency |  |  |  |  | Ocr Currency |
| 23 | ocr_confidence |  |  |  |  | Ocr Confidence |
| 24 | ocr_raw_json |  |  |  |  | Ocr Raw Json |
| 25 | ocr_extracted_at |  |  |  |  | Ocr Extracted timestamp |
| 26 | confirmed_total_amount |  |  |  |  | Confirmed Total Amount |
| 27 | confirmed_deposit_amount |  |  |  |  | Confirmed Deposit Amount |
| 28 | confirmed_currency |  |  |  |  | Confirmed Currency |
| 29 | amounts_confirmed_at |  |  |  |  | Amounts Confirmed timestamp |
| 30 | amounts_confirmed_by |  |  |  |  | Amounts Confirmed By |
| 31 | revenue_recognized_at |  |  |  |  | Revenue Recognized timestamp |

### 1.3.18 `data_anonymization_requests`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | requester_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | target_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 4 | status |  |  |  | Y | Status |
| 5 | reason |  |  |  |  | Reason |
| 6 | resolved_by |  |  |  |  | Resolved By |
| 7 | resolved_at |  |  |  |  | Resolved timestamp |
| 8 | created_at |  |  |  | Y | Created timestamp |

### 1.3.19 `destinations`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | address |  |  |  |  | Address |
| 3 | contact_full_name |  |  |  |  | Contact Full Name |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | email |  |  |  |  | Email |
| 6 | last_updated_price |  |  |  |  | Last Updated Price |
| 7 | latitude |  |  |  |  | Latitude |
| 8 | longitude |  |  |  |  | Longitude |
| 9 | destination_name |  |  |  | Y | Destination Name |
| 10 | phone |  |  |  |  | Phone |
| 11 | status |  |  |  | Y | Status |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | name_i18n |  |  |  |  | Name I18n |
| 14 | address_i18n |  |  |  |  | Address I18n |

### 1.3.20 `device_tokens`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | token |  |  | Y | Y | Token |
| 4 | platform |  |  |  | Y | Platform |
| 5 | device_id |  |  |  |  | Device ID |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.21 `document_metadata`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | bucket_name |  |  |  | Y | Bucket Name |
| 3 | checksum_sha256 |  |  |  |  | Checksum Sha256 |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | etag |  |  |  |  | Etag |
| 6 | mime_type |  |  |  | Y | Mime Type |
| 7 | object_key |  |  |  | Y | Object Key |
| 8 | original_filename |  |  |  |  | Original Filename |
| 9 | size_bytes |  |  |  | Y | Size Bytes |
| 10 | storage_provider |  |  |  | Y | Storage Provider |
| 11 | version_id |  |  |  |  | Version ID |
| 12 | visibility |  |  |  | Y | Visibility |

### 1.3.22 `face_embedding`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | roster_student_id |  | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 3 | embedding |  |  |  | Y | Embedding |
| 4 | quality_score |  |  |  |  | Quality Score |
| 5 | is_primary |  |  |  | Y | Is Primary |
| 6 | status |  |  |  | Y | Status |
| 7 | created_at |  |  |  | Y | Created timestamp |

### 1.3.23 `gps_device_credentials`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 3 | credential_ref |  |  | Y | Y | Credential Ref |
| 4 | encrypted_secret |  |  |  | Y | Encrypted Secret |
| 5 | secret_hash |  |  |  | Y | Secret hash |
| 6 | status |  |  |  | Y | Status |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | rotated_at |  |  |  |  | Rotated timestamp |
| 9 | revoked_at |  |  |  |  | Revoked timestamp |
| 10 | protocol_version |  |  |  | Y | Protocol Version |
| 11 | key_version |  |  |  | Y | Key Version |
| 12 | mqtt_client_id |  |  | Y |  | Mqtt Client ID |
| 13 | mqtt_username |  |  | Y |  | Mqtt Username |
| 14 | encrypted_mqtt_password |  |  |  |  | Encrypted Mqtt Password |
| 15 | mqtt_password_hash |  |  |  |  | Mqtt Password hash |
| 16 | broker_sync_status |  |  |  | Y | Status |
| 17 | broker_sync_attempts |  |  |  | Y | Broker Sync Attempts |
| 18 | broker_sync_next_attempt_at |  |  |  |  | Broker Sync Next Attempt timestamp |
| 19 | broker_synced_at |  |  |  |  | Broker Synced timestamp |
| 20 | grace_expires_at |  |  |  |  | Grace Expires timestamp |
| 21 | revealed_at |  |  |  |  | Revealed timestamp |

### 1.3.24 `gps_devices`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  |  | Created timestamp |
| 3 | credential_ref |  |  |  | Y | Credential Ref |
| 4 | credential_status |  |  |  | Y | Status |
| 5 | device_code |  |  | Y | Y | Device code |
| 6 | last_authenticated_at |  |  |  |  | Last Authenticated timestamp |
| 7 | last_seen_at |  |  |  |  | Last Seen timestamp |
| 8 | signal_status |  |  |  | Y | Status |
| 9 | updated_at |  |  |  |  | Updated timestamp |
| 10 | provisioning_status |  |  |  | Y | Status |
| 11 | broker_sync_error |  |  |  |  | Broker Sync Error |
| 12 | last_message_received_at |  |  |  |  | Last Message Received timestamp |
| 13 | last_position_recorded_at |  |  |  |  | Last Position Recorded timestamp |
| 14 | last_heartbeat_at |  |  |  |  | Last Heartbeat timestamp |
| 15 | battery_level |  |  |  |  | Battery Level |
| 16 | signal_quality |  |  |  |  | Signal Quality |
| 17 | ingestion_boot_id |  |  |  |  | Ingestion Boot ID |
| 18 | ingestion_highest_sequence_no |  |  |  |  | Ingestion Highest Sequence No |
| 19 | ingestion_highest_recorded_at |  |  |  |  | Ingestion Highest Recorded timestamp |
| 20 | ingestion_last_received_at |  |  |  |  | Ingestion Last Received timestamp |
| 21 | ingestion_firmware_version |  |  |  |  | Ingestion Firmware Version |
| 22 | ingestion_sequence_gap_count |  |  |  |  | Ingestion Sequence Gap count |
| 23 | device_status |  |  |  | Y | Status |

### 1.3.25 `incident_reports`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  | bookings.id |  | Y | Foreign key to bookings |
| 3 | tour_instance_id |  |  |  |  | Tour Instance ID |
| 4 | reporter_id |  | accounts.id |  | Y | Foreign key to accounts |
| 5 | reporter_role |  |  |  | Y | Reporter Role |
| 6 | incident_type |  |  |  | Y | Incident Type |
| 7 | severity |  |  |  | Y | Severity |
| 8 | status |  |  |  | Y | Status |
| 9 | title |  |  |  | Y | Title |
| 10 | description |  |  |  |  | Description |
| 11 | incident_time |  |  |  | Y | Incident Time |
| 12 | location_text |  |  |  |  | Location Text |
| 13 | latitude |  |  |  |  | Latitude |
| 14 | longitude |  |  |  |  | Longitude |
| 15 | affected_student_ids |  |  |  |  | Affected Student Ids |
| 16 | last_checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 17 | last_tracker_snapshot |  |  |  |  | Last Tracker Snapshot |
| 18 | acknowledged_by |  | accounts.id |  |  | Foreign key to accounts |
| 19 | acknowledged_at |  |  |  |  | Acknowledged timestamp |
| 20 | resolved_by |  | accounts.id |  |  | Foreign key to accounts |
| 21 | resolved_at |  |  |  |  | Resolved timestamp |
| 22 | resolution_note |  |  |  |  | Resolution Note |
| 23 | is_offline_created |  |  |  | Y | Is Offline Created |
| 24 | created_at |  |  |  | Y | Created timestamp |
| 25 | updated_at |  |  |  | Y | Updated timestamp |
| 26 | operation_plan_id |  | operation_plans.id |  |  | Foreign key to operation_plans |
| 27 | idempotency_key |  |  | Y |  | Idempotency Key |
| 28 | affected_roster_student_ids |  |  |  | Y | Affected Roster Student Ids |
| 29 | tracking_snapshots |  |  |  | Y | Tracking Snapshots |
| 30 | evidences |  |  |  | Y | Evidences |

### 1.3.26 `livestream_session_audiences`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | session_id |  | livestream_sessions.id | Y | Y | Foreign key to livestream_sessions |
| 3 | operation_vehicle_id |  | operation_vehicles.id | Y | Y | Foreign key to operation_vehicles |
| 4 | created_at |  |  |  | Y | Created timestamp |

### 1.3.27 `livestream_sessions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  |  | Y | Y | Tour ID |
| 3 | guide_id |  | accounts.id |  | Y | Foreign key to accounts |
| 4 | livekit_room_id |  |  | Y | Y | Livekit Room ID |
| 5 | egress_id |  |  |  |  | Egress ID |
| 6 | status |  |  |  | Y | Status |
| 7 | s3_url |  |  |  |  | S3 URL |
| 8 | viewer_count |  |  |  | Y | Viewer count |
| 9 | started_at |  |  |  |  | Started timestamp |
| 10 | ended_at |  |  |  |  | Ended timestamp |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | title |  |  |  |  | Title |
| 14 | description |  |  |  |  | Description |
| 15 | thumbnail_url |  |  |  |  | Thumbnail URL |
| 16 | interactions |  |  |  | Y | Interactions |
| 17 | operation_vehicle_id |  | operation_vehicles.id | Y |  | Foreign key to operation_vehicles |
| 18 | checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 19 | audience_scope |  |  |  | Y | Audience Scope |
| 20 | operation_plan_item_id |  | operation_plan_items.id |  |  | Foreign key to operation_plan_items |
| 21 | recording_ready_at |  |  |  |  | Recording Ready timestamp |
| 22 | recording_retention_expires_at |  |  |  |  | Recording Retention Expires timestamp |
| 23 | recording_retention_days |  |  |  |  | Recording Retention Days |
| 24 | recording_retention_policy |  |  |  |  | Recording Retention Policy |

### 1.3.28 `media_face_matches`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | media_id |  | tour_media.id |  | Y | Foreign key to tour_media |
| 3 | student_id |  | booking_roster_students.id |  |  | Foreign key to booking_roster_students |
| 4 | student_display_name |  |  |  |  | Student Display Name |
| 5 | confidence |  |  |  |  | Confidence |
| 6 | bounding_box |  |  |  |  | Bounding Box |
| 7 | provider |  |  |  | Y | Provider |
| 8 | provider_face_id |  |  |  |  | Provider Face ID |
| 9 | match_status |  |  |  | Y | Status |
| 10 | created_at |  |  |  | Y | Created timestamp |

### 1.3.29 `notification_recipients`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | notification_id |  | notifications.id | Y | Y | Foreign key to notifications |
| 3 | account_id |  | accounts.id | Y | Y | Foreign key to accounts |
| 4 | delivery_status |  |  |  | Y | Status |
| 5 | read_at |  |  |  |  | Read timestamp |
| 6 | delivered_at |  |  |  |  | Delivered timestamp |
| 7 | created_at |  |  |  | Y | Created timestamp |

### 1.3.30 `notifications`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | type |  |  |  | Y | Type |
| 3 | priority |  |  |  | Y | Priority |
| 4 | category |  |  |  | Y | Category |
| 5 | title |  |  |  | Y | Title |
| 6 | body |  |  |  | Y | Body |
| 7 | reference_id |  |  |  |  | Reference ID |
| 8 | reference_type |  |  |  |  | Reference Type |
| 9 | payload |  |  |  | Y | Payload |
| 10 | source_event |  |  |  |  | Source Event |
| 11 | created_at |  |  |  | Y | Created timestamp |

### 1.3.31 `operation_checkpoint_events`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | journey_id |  | vehicle_journeys.id |  | Y | Foreign key to vehicle_journeys |
| 3 | checkpoint_id |  | operation_checkpoints.id |  | Y | Foreign key to operation_checkpoints |
| 4 | telemetry_event_id |  | telemetry_events.id |  |  | Foreign key to telemetry_events |
| 5 | actor_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 6 | event_type |  |  |  | Y | Event Type |
| 7 | source |  |  |  | Y | Source |
| 8 | idempotency_key |  |  | Y |  | Idempotency Key |
| 9 | occurred_at |  |  |  | Y | Occurred timestamp |
| 10 | created_at |  |  |  | Y | Created timestamp |

### 1.3.32 `operation_checkpoints`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | sort_order |  |  |  | Y | Sort Order |
| 4 | kind |  |  |  | Y | Kind |
| 5 | activity_id |  | activity_templates.id |  |  | Foreign key to activity_templates |
| 6 | name |  |  |  | Y | Name |
| 7 | description |  |  |  |  | Description |
| 8 | planned_start |  |  |  |  | Planned Start |
| 9 | latitude |  |  |  |  | Latitude |
| 10 | longitude |  |  |  |  | Longitude |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | meal_allergy_confirmed_at |  |  |  |  | Meal Allergy Confirmed timestamp |
| 14 | meal_allergy_confirmed_by |  |  |  |  | Meal Allergy Confirmed By |

### 1.3.33 `operation_plan_items`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | item_kind |  |  |  | Y | Item Kind |
| 4 | anchor_checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 5 | activity_id |  |  |  |  | Activity ID |
| 6 | required |  |  |  | Y | Required |
| 7 | title |  |  |  | Y | Title |
| 8 | planned_start |  |  |  |  | Planned Start |
| 9 | planned_end |  |  |  |  | Planned End |
| 10 | sort_order |  |  |  | Y | Sort Order |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 14 | attendance_config |  |  |  | Y | Attendance Config |
| 15 | livestream_config |  |  |  | Y | Livestream Config |
| 16 | vehicle_inspection_config |  |  |  | Y | Vehicle Inspection Config |

### 1.3.34 `operation_plans`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | booking_id |  |  | Y | Y | Booking ID |
| 3 | booking_version_id |  |  |  |  | Booking Version ID |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | planned_date |  |  |  |  | Planned Date |
| 8 | roster_locked_at |  |  |  |  | Roster Locked timestamp |
| 9 | lead_operator_staff_profile_id |  |  |  |  | Lead Operator Staff Profile ID |
| 10 | tracking_policy |  |  |  |  | Tracking Policy |
| 11 | prep_tasks |  |  |  | Y | Prep Tasks |
| 12 | staff |  |  |  | Y | Staff |
| 13 | insurance_documents |  |  |  | Y | Insurance Documents |
| 14 | school_roster_confirmed_at |  |  |  |  | School Roster Confirmed timestamp |
| 15 | school_roster_confirmed_by |  |  |  |  | School Roster Confirmed By |
| 16 | school_roster_confirmation_channel |  |  |  |  | School Roster Confirmation Channel |
| 17 | school_roster_confirmation_note |  |  |  |  | School Roster Confirmation Note |
| 18 | parent_consent_package |  |  |  | Y | Parent Consent Package |
| 19 | pretrip_checklist_confirmed_at |  |  |  |  | Pretrip Checklist Confirmed timestamp |
| 20 | pretrip_checklist_confirmed_by |  |  |  |  | Pretrip Checklist Confirmed By |

### 1.3.35 `operation_vehicle_rosters`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | operation_vehicle_id |  |  |  | Y | Operation Vehicle ID |
| 4 | roster_student_id |  | booking_roster_students.id | Y | Y | Foreign key to booking_roster_students |
| 5 | assigned_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 6 | active |  |  |  | Y | Active |
| 7 | assigned_at |  |  |  | Y | Assigned timestamp |
| 8 | unassigned_at |  |  |  |  | Unassigned timestamp |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.36 `operation_vehicles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | vehicle_type |  |  |  | Y | Vehicle Type |
| 4 | vehicle_id |  | vehicles.id | Y |  | Foreign key to vehicles |
| 5 | seat_capacity |  |  |  |  | Seat Capacity |
| 6 | plate_number |  |  |  |  | Plate Number |
| 7 | driver_name |  |  |  |  | Driver Name |
| 8 | driver_phone |  |  |  |  | Driver Phone |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |
| 11 | tour_guide_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 12 | tracker_device_code |  |  |  |  | Tracker Device code |
| 13 | external_label |  |  |  |  | External Label |

### 1.3.37 `parent_invitations`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id | Y | Y | Foreign key to accounts |
| 3 | parent_profile_id |  | user_profiles.id |  | Y | Foreign key to user_profiles |
| 4 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 5 | invite_kind |  |  | Y | Y | Invite Kind |
| 6 | token_hash |  |  | Y | Y | Token hash |
| 7 | status |  |  |  | Y | Status |
| 8 | expires_at |  |  |  | Y | Expires timestamp |
| 9 | used_at |  |  |  |  | Used timestamp |
| 10 | revoked_at |  |  |  |  | Revoked timestamp |
| 11 | invited_by_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 12 | last_sent_at |  |  |  | Y | Last Sent timestamp |
| 13 | send_count |  |  |  | Y | Send count |
| 14 | created_at |  |  |  | Y | Created timestamp |
| 15 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.38 `parent_links`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | link_type |  |  |  | Y | Link Type |
| 3 | parent_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 4 | parent_user_id |  |  |  |  | Parent User ID |
| 5 | student_id |  |  |  |  | Student ID |
| 6 | roster_student_id |  |  |  |  | Roster Student ID |
| 7 | operation_plan_id |  |  |  |  | Operation Plan ID |
| 8 | school_id |  |  |  |  | School ID |
| 9 | status |  |  |  |  | Status |
| 10 | link_status |  |  |  |  | Status |
| 11 | student_display_name |  |  |  |  | Student Display Name |
| 12 | guardian_name |  |  |  |  | Guardian Name |
| 13 | relationship |  |  |  |  | Relationship |
| 14 | contact_phone |  |  |  |  | Contact Phone |
| 15 | note |  |  |  |  | Note |
| 16 | linked_at |  |  |  |  | Linked timestamp |
| 17 | expires_at |  |  |  |  | Expires timestamp |
| 18 | revoked_at |  |  |  |  | Revoked timestamp |
| 19 | revoked_reason |  |  |  |  | Revoked Reason |
| 20 | verified_by_system |  |  |  |  | Verified By System |
| 21 | attrs |  |  |  | Y | Attrs |
| 22 | created_at |  |  |  | Y | Created timestamp |
| 23 | updated_at |  |  |  | Y | Updated timestamp |
| 24 | roster_accompanying_id |  | booking_roster_accompanying.id |  |  | Foreign key to booking_roster_accompanying |

### 1.3.39 `roles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | code |  |  | Y | Y | Code |
| 3 | name |  |  |  | Y | Name |
| 4 | description |  |  |  |  | Description |
| 5 | is_system_role |  |  |  | Y | Is System Role |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | permissions |  |  |  | Y | Permissions |

### 1.3.40 `roster_import_batches`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | booking_id |  | bookings.id | Y | Y | Foreign key to bookings |
| 3 | school_id |  | schools.id | Y | Y | Foreign key to schools |
| 4 | uploaded_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 5 | file_name |  |  |  | Y | File Name |
| 6 | file_hash |  |  | Y | Y | File hash |
| 7 | status |  |  |  | Y | Status |
| 8 | total_rows |  |  |  | Y | Total Rows |
| 9 | success_rows |  |  |  | Y | Success Rows |
| 10 | failed_rows |  |  |  | Y | Failed Rows |
| 11 | failure_code |  |  |  |  | Failure code |
| 12 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 13 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 14 | started_at |  |  |  | Y | Started timestamp |
| 15 | completed_at |  |  |  |  | Completed timestamp |

### 1.3.41 `roster_student_medical`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | roster_student_id | Y | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 2 | has_medical_condition |  |  |  | Y | Has Medical Condition |
| 3 | severity |  |  |  | Y | Severity |
| 4 | food_allergies_encrypted |  |  |  |  | Food Allergies Encrypted |
| 5 | other_allergies_encrypted |  |  |  |  | Other Allergies Encrypted |
| 6 | chronic_conditions_encrypted |  |  |  |  | Chronic Conditions Encrypted |
| 7 | medications_encrypted |  |  |  |  | Medications Encrypted |
| 8 | dietary_restrictions_encrypted |  |  |  |  | Dietary Restrictions Encrypted |
| 9 | emergency_note_encrypted |  |  |  |  | Emergency Note Encrypted |
| 10 | updated_at |  |  |  | Y | Updated timestamp |
| 11 | updated_by |  |  |  |  | Updated By |

### 1.3.42 `school_representative_registration_requests`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | status |  |  |  | Y | Status |
| 4 | updated_at |  |  |  | Y | Updated timestamp |
| 5 | version |  |  |  | Y | Version |
| 6 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 7 | profile_id |  | user_profiles.id |  | Y | Foreign key to user_profiles |
| 8 | school_id |  | schools.id |  | Y | Foreign key to schools |

### 1.3.43 `schools`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | address_line |  |  |  | Y | Address Line |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | email |  |  |  |  | Email |
| 5 | name |  |  |  | Y | Name |
| 6 | phone |  |  |  | Y | Phone |
| 7 | status |  |  |  | Y | Status |
| 8 | updated_at |  |  |  | Y | Updated timestamp |
| 9 | website_url |  |  |  |  | Website URL |
| 10 | school_code |  |  | Y |  | School code |
| 11 | latitude |  |  |  |  | Latitude |
| 12 | longitude |  |  |  |  | Longitude |

### 1.3.44 `system_policies`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | category |  |  |  | Y | Category |
| 3 | code |  |  | Y | Y | Code |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | description |  |  |  |  | Description |
| 6 | name |  |  |  | Y | Name |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | updated_by |  | accounts.id |  |  | Foreign key to accounts |
| 9 | value_text |  |  |  | Y | Value Text |
| 10 | value_jsonb |  |  |  |  | Value Jsonb |

### 1.3.45 `telemetry_events`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | accuracy_meters |  |  |  |  | Accuracy Meters |
| 3 | assignment_id |  | tracker_assignments.id |  |  | Foreign key to tracker_assignments |
| 4 | battery_level |  |  |  |  | Battery Level |
| 5 | event_id |  |  | Y |  | Event ID |
| 6 | ingestion_source |  |  |  | Y | Ingestion Source |
| 7 | latitude |  |  |  |  | Latitude |
| 8 | longitude |  |  |  |  | Longitude |
| 9 | nonce_hash |  |  | Y | Y | Nonce hash |
| 10 | received_at |  |  |  | Y | Received timestamp |
| 11 | recorded_at |  |  | Y | Y | Recorded timestamp |
| 12 | sequence_no |  |  | Y |  | Sequence No |
| 13 | signal_quality |  |  |  |  | Signal Quality |
| 14 | signature_hash |  |  |  | Y | Signature hash |
| 15 | source_type |  |  |  | Y | Source Type |
| 16 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 17 | protocol_version |  |  |  | Y | Protocol Version |
| 18 | credential_id |  | gps_device_credentials.id |  |  | Foreign key to gps_device_credentials |
| 19 | boot_id |  |  | Y |  | Boot ID |
| 20 | event_type |  |  |  | Y | Event Type |
| 21 | heading_degrees |  |  |  |  | Heading Degrees |
| 22 | altitude_meters |  |  |  |  | Altitude Meters |
| 23 | firmware_version |  |  |  |  | Firmware Version |
| 24 | buffered |  |  |  | Y | Buffered |
| 25 | filtered_latitude |  |  |  |  | Filtered Latitude |
| 26 | filtered_longitude |  |  |  |  | Filtered Longitude |
| 27 | quality_status |  |  |  | Y | Status |
| 28 | quality_flags |  |  |  | Y | Quality Flags |
| 29 | processed_at |  |  |  |  | Processed timestamp |

### 1.3.46 `tour_closing_checklists`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | status |  |  |  | Y | Status |
| 4 | gates |  |  |  | Y | Gates |
| 5 | report_snapshot |  |  |  |  | Report Snapshot |
| 6 | feedbacks |  |  |  | Y | Feedbacks |
| 7 | completed_at |  |  |  |  | Completed timestamp |
| 8 | completed_by |  |  |  |  | Completed By |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.47 `tour_media`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | activity_id |  |  |  |  | Activity ID |
| 3 | caption |  |  |  |  | Caption |
| 4 | captured_at |  |  |  |  | Captured timestamp |
| 5 | checkpoint_id |  |  |  |  | Checkpoint ID |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | document_metadata_id |  |  |  | Y | Document Metadata ID |
| 8 | face_processing_error |  |  |  |  | Face Processing Error |
| 9 | face_processing_status |  |  |  | Y | Status |
| 10 | media_type |  |  |  | Y | Media Type |
| 11 | rejection_reason |  |  |  |  | Rejection Reason |
| 12 | reviewed_at |  |  |  |  | Reviewed timestamp |
| 13 | reviewed_by_account_id |  |  |  |  | Reviewed By Account ID |
| 14 | status |  |  |  | Y | Status |
| 15 | tour_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 16 | updated_at |  |  |  | Y | Updated timestamp |
| 17 | uploader_account_id |  |  |  | Y | Uploader Account ID |
| 18 | uploader_role |  |  |  | Y | Uploader Role |
| 19 | face_matches |  |  |  | Y | Face Matches |
| 20 | operation_vehicle_id |  |  |  |  | Operation Vehicle ID |
| 21 | group_id |  |  |  |  | Group ID |
| 22 | interactions |  |  |  | Y | Interactions |
| 23 | incident_id |  |  |  |  | Incident ID |

### 1.3.48 `tour_package_images`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_package_id |  | tour_packages.id | Y | Y | Foreign key to tour_packages |
| 3 | document_metadata_id |  | document_metadata.id |  | Y | Foreign key to document_metadata |
| 4 | caption |  |  |  |  | Caption |
| 5 | sort_order |  |  |  | Y | Sort Order |
| 6 | is_cover |  |  |  | Y | Is Cover |
| 7 | created_by_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 8 | created_at |  |  |  | Y | Created timestamp |
| 9 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.49 `tour_package_itinerary_item`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | updated_at |  |  |  | Y | Updated timestamp |
| 4 | activity_id |  | activity_templates.id |  |  | Foreign key to activity_templates |
| 5 | tour_package_id |  | tour_packages.id |  | Y | Foreign key to tour_packages |
| 6 | kind |  |  |  | Y | Kind |
| 7 | title |  |  |  |  | Title |
| 8 | description |  |  |  |  | Description |
| 9 | sort_order |  |  |  | Y | Sort Order |
| 10 | day_no |  |  |  | Y | Day No |
| 11 | time_of_day |  |  |  | Y | Time Of Day |

### 1.3.50 `tour_packages`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | base_price |  |  |  |  | Base Price |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | created_by_staff_profile_id |  |  |  | Y | Created By Staff Profile ID |
| 5 | description |  |  |  |  | Description |
| 6 | duration_days |  |  |  |  | Duration Days |
| 7 | max_capacity |  |  |  |  | Max Capacity |
| 8 | min_capacity |  |  |  |  | Min Capacity |
| 9 | name |  |  |  | Y | Name |
| 10 | status |  |  |  | Y | Status |
| 11 | target_grade |  |  |  |  | Target Grade |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | updated_by_staff_profile_id |  |  |  |  | Updated By Staff Profile ID |
| 14 | tags |  |  |  | Y | Tags |
| 15 | name_i18n |  |  |  |  | Name I18n |
| 16 | target_grade_i18n |  |  |  |  | Target Grade I18n |
| 17 | description_i18n |  |  |  |  | Description I18n |

### 1.3.51 `tracker_assignments`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | active |  |  |  | Y | Active |
| 3 | assigned_at |  |  |  |  | Assigned timestamp |
| 4 | created_at |  |  |  |  | Created timestamp |
| 5 | operation_plan_id |  | operation_plans.id |  |  | Foreign key to operation_plans |
| 6 | replaced |  |  |  | Y | Replaced |
| 7 | replaced_at |  |  |  |  | Replaced timestamp |
| 8 | selected_tracker_reason |  |  |  |  | Selected Tracker Reason |
| 9 | target_type |  |  |  | Y | Target Type |
| 10 | updated_at |  |  |  |  | Updated timestamp |
| 11 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 12 | operation_vehicle_id |  |  | Y |  | Operation Vehicle ID |
| 13 | roster_student_id |  | booking_roster_students.id | Y |  | Foreign key to booking_roster_students |
| 14 | assigned_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 15 | version |  |  |  | Y | Version |
| 16 | target_id |  |  |  |  | Target ID |
| 17 | school_confirmed_authorization |  |  |  |  | School Confirmed Authorization |
| 18 | eta_by_checkpoint |  |  |  | Y | Eta By Checkpoint |
| 19 | geofence_states |  |  |  | Y | Geofence States |
| 20 | last_location |  |  |  |  | Last Location |

### 1.3.52 `tracking_alerts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | assignment_id |  | tracker_assignments.id |  |  | Foreign key to tracker_assignments |
| 4 | device_id |  | gps_devices.id |  |  | Foreign key to gps_devices |
| 5 | alert_type |  |  |  | Y | Alert Type |
| 6 | severity |  |  |  | Y | Severity |
| 7 | status |  |  |  | Y | Status |
| 8 | dedupe_key |  |  | Y | Y | Dedupe Key |
| 9 | title |  |  |  | Y | Title |
| 10 | message |  |  |  | Y | Message |
| 11 | evidence |  |  |  | Y | Evidence |
| 12 | first_occurred_at |  |  |  | Y | First Occurred timestamp |
| 13 | last_occurred_at |  |  |  | Y | Last Occurred timestamp |
| 14 | acknowledged_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 15 | acknowledged_at |  |  |  |  | Acknowledged timestamp |
| 16 | resolved_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 17 | resolved_at |  |  |  |  | Resolved timestamp |
| 18 | resolution_note |  |  |  |  | Resolution Note |
| 19 | escalation_level |  |  |  | Y | Escalation Level |
| 20 | next_escalation_at |  |  |  |  | Next Escalation timestamp |
| 21 | created_at |  |  |  | Y | Created timestamp |
| 22 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.53 `transactions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | amount |  |  |  | Y | Amount |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | type |  |  |  | Y | Type |
| 5 | contract_id |  | contracts.id |  | Y | Foreign key to contracts |

### 1.3.54 `transport_providers`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | name |  |  |  | Y | Name |
| 3 | contact_person_full_name |  |  |  |  | Contact Person Full Name |
| 4 | contact_person_gender |  |  |  |  | Contact Person Gender |
| 5 | contact |  |  |  |  | Contact |
| 6 | address |  |  |  |  | Address |
| 7 | status |  |  |  | Y | Status |
| 8 | created_at |  |  |  | Y | Created timestamp |
| 9 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.55 `trip_field_grants`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 4 | accompanying_id |  | booking_roster_accompanying.id | Y | Y | Foreign key to booking_roster_accompanying |
| 5 | participant_role |  |  |  | Y | Participant Role |
| 6 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 7 | vehicle_scope |  |  |  | Y | Vehicle Scope |
| 8 | capabilities |  |  |  | Y | Capabilities |
| 9 | status |  |  |  | Y | Status |
| 10 | starts_at |  |  |  | Y | Starts timestamp |
| 11 | expires_at |  |  |  | Y | Expires timestamp |
| 12 | invitation_id |  | parent_invitations.id |  |  | Foreign key to parent_invitations |
| 13 | created_at |  |  |  | Y | Created timestamp |
| 14 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.56 `user_profiles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id | Y |  | Foreign key to accounts |
| 3 | role_type |  |  | Y | Y | Role Type |
| 4 | school_id |  |  |  |  | School ID |
| 5 | contact_email |  |  |  |  | Contact Email |
| 6 | contact_phone |  |  |  |  | Contact Phone |
| 7 | department |  |  |  |  | Department |
| 8 | full_name |  |  |  |  | Full Name |
| 9 | position_title |  |  |  |  | Position Title |
| 10 | participation_reason |  |  |  |  | Participation Reason |
| 11 | created_by_account_id |  |  |  |  | Created By Account ID |
| 12 | guide_code |  |  | Y |  | Guide code |
| 13 | license_url |  |  |  |  | License URL |
| 14 | status |  |  |  |  | Status |
| 15 | attrs |  |  |  | Y | Attrs |
| 16 | created_at |  |  |  | Y | Created timestamp |
| 17 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.57 `vehicle_journeys`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | operation_vehicle_id |  | operation_vehicles.id | Y | Y | Foreign key to operation_vehicles |
| 4 | service_date |  |  |  | Y | Service Date |
| 5 | status |  |  |  | Y | Status |
| 6 | departed_at |  |  |  |  | Departed timestamp |
| 7 | arrived_at |  |  |  |  | Arrived timestamp |
| 8 | completed_at |  |  |  |  | Completed timestamp |
| 9 | started_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 10 | completed_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 11 | version |  |  |  | Y | Version |
| 12 | created_at |  |  |  | Y | Created timestamp |
| 13 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.58 `vehicles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | plate_number |  |  | Y | Y | Plate Number |
| 3 | provider_id |  | transport_providers.id |  | Y | Foreign key to transport_providers |
| 4 | status |  |  |  | Y | Status |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | type_name |  |  |  |  | Type Name |
| 8 | seat_capacity |  |  |  |  | Seat Capacity |
| 9 | last_updated_price |  |  |  |  | Last Updated Price |
