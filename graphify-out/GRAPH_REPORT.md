# Graph Report - graphification-check-90d8cc  (2026-11-29)

## Corpus Check
- 450 files · ~165,231 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 5, .service 4, .example 3)

## Summary
- 3658 nodes · 10287 edges · 178 communities (122 shown, 56 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 744 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `81e5e2fc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- lib/types.ts
- whatsapp.service.ts
- exams/views.py
- cn
- App.tsx
- SchoolProfile
- app.ts
- Section
- setup_school.py
- class-variance-authority
- admissions/views.py
- frontend/package.json
- setup_school.py
- core/backup.py
- AssessmentViewSet
- utils.ts
- admissions/tests.py
- react
- labels.ts
- whatsapp
- setup_wizard.py
- chatbot.controller.ts
- env.ts
- server/package.json
- users/views.py
- portal/views.py
- Invoice
- academics/views.py
- bulk_import.py
- Button
- AdmissionApplication
- ErrorNote
- fees/views.py
- whatsapp-report.service.ts
- as_api_errors
- exams/pdf.py
- Setup.tsx
- auth.controller.ts
- report_table
- campaign.service.ts
- ISafeModeStore
- core/views.py
- dependencies
- fees/services.py
- openai-assistant.service.ts
- PrivateStorage
- OutgoingMessage
- toast.tsx
- form.tsx
- RedisSafeModeStore
- lucide-react
- as_user
- PeriodSlot
- pagination.tsx
- reminder.service.ts
- Student
- devDependencies
- MemorySafeModeStore
- has_capability
- message.service.ts
- SchoolClass
- exams/views.py
- HeroScene.tsx
- safemode/index.ts
- User
- compilerOptions
- compilerOptions
- templates.py
- portal/tests.py
- command.tsx
- api.ts
- tables.py
- fees/admin.py
- test_setup_school.py
- outbox.py
- StaffUserSerializer
- list_backups
- components.json
- compilerOptions
- StudentViewSet
- seo.py
- whatsapp.py
- carousel.tsx
- captcha.py
- StudentGuardian
- test_setup_wizard.py
- parent_login.py
- whatsapp-builder.service.ts
- test_captcha.py
- Enrollment
- chart.tsx
- compilerOptions
- Blastup WhatsApp server (kalpintelligence/Blastup)
- VPS deployment guide (Ubuntu 24.04)
- core/models.py
- SchoolProfileSerializer
- run
- widget.js
- conftest.py
- LKMS school management system
- UPI QR payment with staff verification
- Invoice and receipt numbering
- navigation-menu.tsx
- migrate-safemode.ts
- WhatsApp alerts
- Admission workflow (submitted to admitted)
- AcademicSession
- students/tests.py
- drawer.tsx
- Board/school format checklist
- users/models.py
- Command
- send_whatsapp.py
- admission_options
- _FakeBlastup
- Setup wizard (deploy/setup_wizard.py)
- os
- manage.py
- OptOut
- wa
- academics/admin.py
- django_apps
- backup_status
- assessments/tests.py
- UpiSubmission
- OutgoingMessageSerializer
- input-otp.tsx
- SafeModeTier
- InvoiceListSerializer
- .periods
- Answers
- Report
- PageSizePagination
- installment_plan
- Lotus Kids School Fee UPI QR Code (example)
- admin
- compression
- express-validator
- update.sh
- pino-pretty
- lkms-backend
- scripts
- CLAUDE.md
- prettier
- swagger-ui-express
- ts-jest
- ts-node-dev
- @types/bcryptjs
- @types/compression
- @types/cookie-parser
- @types/jsonwebtoken
- winston
- xss-clean
- zod@^3.23.8

## God Nodes (most connected - your core abstractions)
1. `cn()` - 254 edges
2. `Button` - 116 edges
3. `react` - 86 edges
4. `ErrorNote()` - 85 edges
5. `Input` - 82 edges
6. `SchoolProfile` - 75 edges
7. `record()` - 64 edges
8. `Panel()` - 64 edges
9. `Field()` - 57 edges
10. `Enrollment` - 56 edges

## Surprising Connections (you probably didn't know these)
- `robots.txt disallow all` --conceptually_related_to--> `whatsapp service (Blastup server)`  [INFERRED]
  whatsapp-server/server/public/robots.txt → docker-compose.yml
- `Admission workflow (submitted to admitted)` --semantically_similar_to--> `Multi-School Admission Workflow`  [INFERRED] [semantically similar]
  docs/ADMISSIONS.md → docs/ACHARYA_README.md
- `test_only_one_current_session()` --uses--> `AcademicSession`  [INFERRED]
  backend/academics/tests.py → backend/academics/models.py
- `AttendanceDaySerializer` --uses--> `AttendanceRecord`  [INFERRED]
  backend/portal/serializers.py → backend/attendance/models.py
- `test_every_report_runs()` --uses--> `AttendanceRecord`  [INFERRED]
  backend/portal/test_tables.py → backend/attendance/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **New school onboarding** — docs_new_school_answers_file, docs_new_school_setup_wizard, docs_new_school_setup_school_command, docs_student_import_bulk_import, docs_board_checks_board_format_checklist [EXTRACTED 1.00]
- **Scheduled server jobs (backup, fee reminders, WhatsApp sender)** — docs_backups_lkms_backup_timer, docs_deploy_lkms_fee_reminders_timer, docs_deploy_lkms_whatsapp_sender, docs_deploy_vps_deployment [EXTRACTED 1.00]
- **Invoice to UPI payment to staff-verified receipt** — docs_fees_invoice, docs_fees_pay_link, docs_fees_upi_qr_payment, docs_fees_send_fee_reminders, docs_whatsapp_whatsapp_alerts [EXTRACTED 1.00]

## Communities (178 total, 56 thin omitted)

### Community 0 - "lib/types.ts"
Cohesion: 0.04
Nodes (64): TimetableGrid(), ATTENDANCE_LABELS, WEEKDAYS, useChildren(), ApplicationListItem, Assessment, AttendanceMonthRow, AttendanceSheet (+56 more)

### Community 1 - "whatsapp.service.ts"
Cohesion: 0.07
Nodes (37): @whiskeysockets/baileys, @whiskeysockets/baileys@^6.7.16, deleteSession(), getQR(), getStatus(), logout(), Chat, chatSchema (+29 more)

### Community 2 - "exams/views.py"
Cohesion: 0.06
Nodes (27): bands(), grade_for(), percent(), ExamTerm, Meta, GradeBand, Meta, ReportCardEntry (+19 more)

### Community 3 - "cn"
Cohesion: 0.04
Nodes (86): navClass(), navClass(), Breadcrumb, BreadcrumbEllipsis(), BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage (+78 more)

### Community 4 - "App.tsx"
Cohesion: 0.07
Nodes (48): App(), queryClient, PhotoReel(), ReelButton(), PublicLayout(), SchoolName(), StaffHome(), StaffLayout() (+40 more)

### Community 5 - "SchoolProfile"
Cohesion: 0.09
Nodes (18): tc_pdf(), png_file(), SchoolProfile, Meta, test_switching_it_off(), test_admin_sets_logo_qr_and_colour(), test_gallery_admin_adds_photos_everyone_sees_them(), test_health_and_public_school() (+10 more)

### Community 6 - "app.ts"
Cohesion: 0.09
Nodes (33): express, authenticate(), AuthRequest, requireAdmin(), apiLimiter, loginLimiter, qrLimiter, sendLimiter (+25 more)

### Community 7 - "Section"
Cohesion: 0.09
Nodes (24): Section, Meta, can_take_attendance(), sees_all(), teacher_sections(), AttendanceRecord, Meta, Status (+16 more)

### Community 8 - "setup_school.py"
Cohesion: 0.04
Nodes (41): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+33 more)

### Community 9 - "class-variance-authority"
Cohesion: 0.21
Nodes (11): class-variance-authority@^0.7.1, @radix-ui/react-toggle@^1.1.9, @radix-ui/react-toggle-group@^1.1.10, ToggleGroup, ToggleGroupContext, ToggleGroupItem, Toggle, toggleVariants (+3 more)

### Community 10 - "admissions/views.py"
Cohesion: 0.04
Nodes (49): EnrollmentSerializer, Meta, AdmissionApplicationAdmin, DocumentInline, DocumentTypeAdmin, HistoryInline, ApplicationDocument, Meta (+41 more)

### Community 11 - "frontend/package.json"
Cohesion: 0.03
Nodes (85): dependencies, axios@^1.12.1, date-fns@^3.6.0, fflate@^0.8.2, @hookform/resolvers@^3.10.0, next-themes@^0.3.0, @radix-ui/react-aspect-ratio@^1.1.7, @radix-ui/react-collapsible@^1.1.11 (+77 more)

### Community 12 - "setup_school.py"
Cohesion: 0.15
Nodes (14): ask(), ask_yes(), check_amount(), check_colour(), check_list(), choice(), class_code(), Command (+6 more)

### Community 13 - "core/backup.py"
Cohesion: 0.10
Nodes (22): backup_dir(), BackupError, check(), copy_offsite(), create_backup(), _db(), _dump_database(), _last_migrations() (+14 more)

### Community 14 - "AssessmentViewSet"
Cohesion: 0.11
Nodes (15): can_enter_marks(), AssessmentAdmin, MarkInline, Assessment, Meta, Mark, Meta, AssessmentSerializer (+7 more)

### Community 15 - "utils.ts"
Cohesion: 0.05
Nodes (30): clsx@^2.1.1, @radix-ui/react-avatar@^1.1.10, @radix-ui/react-hover-card@^1.1.14, @radix-ui/react-popover@^1.1.14, @radix-ui/react-progress@^1.1.7, @radix-ui/react-scroll-area@^1.2.9, @radix-ui/react-separator@^1.1.7, @radix-ui/react-slider@^1.3.5 (+22 more)

### Community 16 - "admissions/tests.py"
Cohesion: 0.13
Nodes (29): AdmissionApplication, Meta, Status, apply(), approved_application(), test_aadhaar_is_masked_for_office_staff(), test_admit_checks_section_class_and_capacity(), test_admit_creates_student_guardians_and_enrollment() (+21 more)

### Community 17 - "react"
Cohesion: 0.15
Nodes (30): Challenge, Field(), FieldProps, Alert, AlertDescription, alertVariants, api, ApiError (+22 more)

### Community 18 - "labels.ts"
Cohesion: 0.06
Nodes (52): CaptchaGate(), ACCEPT, DocumentUploader(), Props, UploadedState, INVOICE_STYLE, STATUS_STYLE, StatusBadge() (+44 more)

### Community 19 - "whatsapp"
Cohesion: 0.05
Nodes (37): context, dockerfile, MONGODB_URI, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, REDIS_URL, interval (+29 more)

### Community 20 - "setup_wizard.py"
Cohesion: 0.09
Nodes (29): ask(), ask_settings(), ask_yes(), backend_values(), check_absolute(), check_db_name(), check_domain(), check_email() (+21 more)

### Community 21 - "chatbot.controller.ts"
Cohesion: 0.07
Nodes (32): handleWidgetMessage(), replyToLead(), updateChatbot(), testKnowledgeQuery(), Chatbot, chatbotRuleSchema, chatbotSchema, IChatbot (+24 more)

### Community 22 - "env.ts"
Cohesion: 0.06
Nodes (47): @hapi/boom, jsonwebtoken, mongoose, createApp(), attemptConnection(), connectDatabase(), disconnectDatabase(), env (+39 more)

### Community 23 - "server/package.json"
Cohesion: 0.11
Nodes (18): cors, helmet, qrcode, @types/qrcode, @types/uuid, author, cors@^2.8.5, helmet@^7.1.0 (+10 more)

### Community 24 - "users/views.py"
Cohesion: 0.07
Nodes (20): ChangePasswordSerializer, IssuedCodeSerializer, LoginSerializer, MeSerializer, Meta, ParentCodeRequestSerializer, ParentCodeVerifySerializer, PermissionMatrixSerializer (+12 more)

### Community 25 - "portal/views.py"
Cohesion: 0.09
Nodes (35): report_cards_pdf(), pdf_download(), Payment, Meta, Mode, Status, pdf_response(), AlertsPreferenceSerializer (+27 more)

### Community 26 - "Invoice"
Cohesion: 0.12
Nodes (33): Invoice, Meta, Status, class1(), current(), frontend_url(), generate(), invoice() (+25 more)

### Community 27 - "academics/views.py"
Cohesion: 0.09
Nodes (25): TeachingAssignment, Meta, AcademicSessionSerializer, Meta, PeriodSlotSerializer, Meta, SchoolClassSerializer, Meta (+17 more)

### Community 28 - "bulk_import.py"
Cohesion: 0.16
Nodes (22): _aadhaar(), check(), fail(), take(), _choice(), _class_lookup(), Column, _date() (+14 more)

### Community 29 - "Button"
Cohesion: 0.14
Nodes (55): NativeSelect(), InvoiceBadge(), Button, Input, Table, TableBody, TableCell, TableFooter (+47 more)

### Community 30 - "AdmissionApplication"
Cohesion: 0.15
Nodes (12): hash_token(), add_document(), admit(), age_on(), approve(), check_age(), create_application(), _find_or_create_guardian() (+4 more)

### Community 31 - "ErrorNote"
Cohesion: 0.07
Nodes (52): OneTimeSecret(), ErrorNote(), Badge(), BadgeProps, badgeVariants, Action, ActionType, actionTypes (+44 more)

### Community 32 - "fees/views.py"
Cohesion: 0.07
Nodes (32): Command, FeeHead, Meta, Installment, Meta, ApproveUpiSerializer, FeeAmountBulkSerializer, FeeAmountRowSerializer (+24 more)

### Community 33 - "whatsapp-report.service.ts"
Cohesion: 0.18
Nodes (15): DeliveryStatus, historyEntrySchema, IReminder, Reminder, ReminderActionType, reminderSchema, ReminderStatus, campaignReport() (+7 more)

### Community 34 - "as_api_errors"
Cohesion: 0.07
Nodes (22): client_ip(), as_api_errors(), ConcessionSerializer, Meta, DecisionSerializer, GenerateInvoicesSerializer, PaymentSerializer, Meta (+14 more)

### Community 35 - "exams/pdf.py"
Cohesion: 0.18
Nodes (7): _d(), draw_report_card(), grid_row(), _fit(), receipt_pdf(), total(), _rupees()

### Community 36 - "Setup.tsx"
Cohesion: 0.17
Nodes (23): Panel(), TabsContent, TabsList, TabsTrigger, ALL, sectionLabel(), useSections(), useSessions() (+15 more)

### Community 37 - "auth.controller.ts"
Cohesion: 0.15
Nodes (17): deleteApiKey(), changePassword(), COOKIE_OPTIONS, login(), logout(), register(), updateAISettings(), uploadChatTraining() (+9 more)

### Community 38 - "report_table"
Cohesion: 0.47
Nodes (3): _plain(), report_list(), report_table()

### Community 39 - "campaign.service.ts"
Cohesion: 0.06
Nodes (49): deleteCampaign(), getCampaign(), getCampaignLogs(), listCampaigns(), reCampaign(), deleteMessage(), getChats(), getMessages() (+41 more)

### Community 40 - "ISafeModeStore"
Cohesion: 0.13
Nodes (4): createSafeModeRouter(), SafeModeManager, ISafeModeStore, main()

### Community 41 - "core/views.py"
Cohesion: 0.14
Nodes (8): PublicSchoolSerializer, Meta, CaptchaView, health(), _picture_response(), public_school(), school_logo(), school_upi_qr()

### Community 42 - "dependencies"
Cohesion: 0.07
Nodes (30): bcryptjs, cookie-parser, express-mongo-sanitize, express-rate-limit, hpp, ioredis, pino, sharp (+22 more)

### Community 43 - "fees/services.py"
Cohesion: 0.06
Nodes (26): record(), GalleryViewSet, GradeBandViewSet, Concession, Kind, Meta, Status, InvoiceLine (+18 more)

### Community 44 - "openai-assistant.service.ts"
Cohesion: 0.08
Nodes (36): getAICreditStatus(), AITrainingMessage, schema, ChatbotLead, chatbotLeadMessageSchema, chatbotLeadSchema, IChatbotLead, IChatbotLeadData (+28 more)

### Community 46 - "OutgoingMessage"
Cohesion: 0.12
Nodes (26): OutgoingMessage, Kind, Meta, Status, send_due(), _alerts(), request_code(), test_absence_alert_only_for_today_and_only_once() (+18 more)

### Community 47 - "toast.tsx"
Cohesion: 0.24
Nodes (12): @radix-ui/react-toast@^1.2.14, Toast, ToastAction, ToastActionElement, ToastClose, ToastDescription, ToastProps, ToastTitle (+4 more)

### Community 48 - "form.tsx"
Cohesion: 0.13
Nodes (18): @radix-ui/react-label@^2.1.7, @radix-ui/react-slot@^1.2.3, react-hook-form@^7.61.1, FormControl, FormDescription, FormFieldContext, FormFieldContextValue, FormItem (+10 more)

### Community 50 - "lucide-react"
Cohesion: 0.07
Nodes (27): lucide-react@^0.462.0, @radix-ui/react-accordion@^1.2.11, @radix-ui/react-checkbox@^1.3.2, @radix-ui/react-radio-group@^1.3.7, @radix-ui/react-select@^2.2.5, react-resizable-panels@^2.1.9, AccordionContent, AccordionItem (+19 more)

### Community 51 - "as_user"
Cohesion: 0.12
Nodes (24): payload(), school_day(), test_class_teacher_marks_and_corrects_attendance(), test_future_dates_and_old_dates_are_refused_for_teachers(), test_month_summary(), test_students_from_other_sections_are_refused(), test_subject_teacher_can_view_but_not_mark(), test_teacher_of_another_class_cannot_see_the_register() (+16 more)

### Community 52 - "PeriodSlot"
Cohesion: 0.15
Nodes (9): PeriodSlot, Meta, TimetableEntry, Meta, Weekday, test_only_one_current_session(), test_teacher_sees_only_own_sections_and_timetable(), test_timetable_refuses_a_teacher_in_two_places_at_once() (+1 more)

### Community 53 - "pagination.tsx"
Cohesion: 0.09
Nodes (24): @radix-ui/react-alert-dialog@^1.1.14, react-day-picker@^8.10.1, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter(), AlertDialogHeader() (+16 more)

### Community 54 - "reminder.service.ts"
Cohesion: 0.14
Nodes (28): cancel(), update(), Contact, IContact, cancelTask(), createReminderFromMessage(), createSendMessage(), deliveryJid() (+20 more)

### Community 55 - "Student"
Cohesion: 0.20
Nodes (19): Student, Meta, Status, jpeg(), photo_zip(), row(), sheet(), test_browser_flow_checks_photo_names_then_uploads_photos_by_admission_number() (+11 more)

### Community 56 - "devDependencies"
Cohesion: 0.07
Nodes (29): jest, ts-node, @types/cors, @types/express, @types/hpp, @types/jest, @types/multer, @types/swagger-jsdoc (+21 more)

### Community 58 - "has_capability"
Cohesion: 0.12
Nodes (8): has_capability(), Notice, Audience, Meta, NoticeSerializer, Meta, NoticeViewSet, send_to_parents()

### Community 59 - "message.service.ts"
Cohesion: 0.07
Nodes (43): multer, multer@^1.4.5-lts.1, getChat(), markRead(), fileFilter(), sendAudio(), sendButton(), sendDocument() (+35 more)

### Community 60 - "SchoolClass"
Cohesion: 0.15
Nodes (7): SchoolClass, Meta, Subject, Meta, Command, current_session_dates(), seed_reference_data()

### Community 61 - "exams/views.py"
Cohesion: 0.05
Nodes (17): BackupFileSerializer, GalleryPhoto, Meta, Can(), has_permission(), ReadOrManage, roles_for(), AuditLogSerializer (+9 more)

### Community 62 - "HeroScene.tsx"
Cohesion: 0.24
Nodes (12): canRun3D(), Hero3D(), HeroFallback(), HeroScene, blockFace(), build(), canvas(), HeroScene() (+4 more)

### Community 63 - "safemode/index.ts"
Cohesion: 0.25
Nodes (12): safeModeErrorHandler(), SafeModeError, SafeModeErrorCode, computeNextTier(), getTierConfig(), LINK_REGEX, SENDING_WINDOW_END_UTC, SENDING_WINDOW_START_UTC (+4 more)

### Community 64 - "User"
Cohesion: 0.17
Nodes (10): _client(), make_user(), User, Role, test_login_returns_tokens_and_capabilities(), test_logout_blacklists_refresh_token(), test_principal_cannot_create_or_reset_administrators(), test_reset_password_forces_a_change() (+2 more)

### Community 65 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, baseUrl, isolatedModules, jsx, lib, module, moduleDetection (+12 more)

### Community 66 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, declaration, declarationMap, emitDecoratorMetadata, esModuleInterop, experimentalDecorators, forceConsistentCasingInFileNames, lib (+12 more)

### Community 67 - "templates.py"
Cohesion: 0.21
Nodes (17): _about(), admission_status_changed(), admission_submitted(), attendance_absent(), _date(), fee_payment_received(), fee_reminder(), fee_upi_rejected() (+9 more)

### Community 68 - "portal/tests.py"
Cohesion: 0.20
Nodes (10): code_from_log(), sign_in(), test_code_works_once_and_expires(), test_parent_accounts_cannot_use_staff_login(), test_parent_cannot_use_staff_pages_or_other_children(), test_parent_fees_show_pay_link_and_receipts(), test_parent_signs_in_with_a_code_and_sees_both_children(), test_teachers_cannot_issue_parent_codes() (+2 more)

### Community 69 - "command.tsx"
Cohesion: 0.11
Nodes (19): cmdk@^1.1.1, @radix-ui/react-dialog@^1.1.14, Command, CommandDialog(), CommandDialogProps, CommandEmpty, CommandGroup, CommandInput (+11 more)

### Community 70 - "api.ts"
Cohesion: 0.17
Nodes (18): describeError(), fetchFileUrl(), onSignedOut(), readRefresh(), refreshAccess(), request(), RequestOptions, send() (+10 more)

### Community 71 - "tables.py"
Cohesion: 0.23
Nodes (14): admissions(), attendance(), ColumnSerializer, fee_dues(), _label(), low_attendance(), _month(), _pct() (+6 more)

### Community 72 - "fees/admin.py"
Cohesion: 0.16
Nodes (11): ConcessionAdmin, FeeAmountInline, FeeHeadAdmin, InstallmentAdmin, InvoiceAdmin, LineInline, PaymentAdmin, PaymentInline (+3 more)

### Community 73 - "test_setup_school.py"
Cohesion: 0.15
Nodes (10): Person, run(), test_accept_defaults_stops_at_a_missing_answer(), test_green_valley_from_its_answers_file_without_questions(), test_lotus_kids_interactively(), test_replaces_placeholder_classes_and_fees(), test_running_again_keeps_everything(), band() (+2 more)

### Community 74 - "outbox.py"
Cohesion: 0.17
Nodes (9): due_messages(), expire_stale(), _failed(), in_quiet_hours(), queue(), _redact(), send_one(), sent_in_last_minute() (+1 more)

### Community 75 - "StaffUserSerializer"
Cohesion: 0.13
Nodes (5): _mobile(), StaffUserSerializer, Meta, StaffUserViewSet, temporary_password()

### Community 76 - "list_backups"
Cohesion: 0.14
Nodes (6): list_backups(), prune(), _stamp(), to_keep(), Command, test_retention_keeps_daily_weekly_and_monthly()

### Community 77 - "components.json"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 78 - "compilerOptions"
Cohesion: 0.12
Nodes (15): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+7 more)

### Community 79 - "StudentViewSet"
Cohesion: 0.18
Nodes (3): StudentListSerializer, Meta, StudentViewSet

### Community 80 - "seo.py"
Cohesion: 0.36
Nodes (6): _base_url(), _class_range(), _head(), page(), robots(), sitemap()

### Community 81 - "whatsapp.py"
Cohesion: 0.13
Nodes (10): summary(), test_http_client_talks_to_the_blastup_api(), qr_view(), reconnect_view(), status_view(), _call(), qr_code(), reconnect() (+2 more)

### Community 82 - "carousel.tsx"
Cohesion: 0.16
Nodes (15): embla-carousel-react@^8.6.0, Carousel, CarouselApi, CarouselContent, CarouselContext, CarouselContextProps, CarouselItem, CarouselNext (+7 more)

### Community 83 - "captcha.py"
Cohesion: 0.16
Nodes (8): _answer_hash(), enabled(), new_challenge(), _picture(), require(), _use_once(), verify_answer(), UsedCaptcha

### Community 84 - "StudentGuardian"
Cohesion: 0.13
Nodes (9): AttendanceRecordAdmin, NoticeAdmin, GuardianAdmin, StudentAdmin, StudentGuardianInline, StudentGuardian, Meta, StudentGuardianSerializer (+1 more)

### Community 85 - "test_setup_wizard.py"
Cohesion: 0.15
Nodes (9): answer(), repo(), test_dry_run_as_root_only_shows_commands(), test_first_run_writes_settings(), test_not_saving_changes_nothing(), test_running_again_keeps_secrets_and_other_settings(), test_school_answers_file_suggests_the_answers(), wizard() (+1 more)

### Community 86 - "parent_login.py"
Cohesion: 0.18
Nodes (11): LoginCode, Meta, Source, children_for_phone(), has_children(), _hash(), issue_code(), _new_code() (+3 more)

### Community 87 - "whatsapp-builder.service.ts"
Cohesion: 0.24
Nodes (13): createCampaign(), createCampaign(), CampaignDraft, campaigns, FlowDraft, flows, handleCampaign(), handleFlow() (+5 more)

### Community 88 - "test_captcha.py"
Cohesion: 0.20
Nodes (3): readable(), solve(), test_application_needs_a_pass_used_once()

### Community 89 - "Enrollment"
Cohesion: 0.05
Nodes (30): Enrollment, Meta, Status, TransferCertificateAdmin, TransferCertificate, Meta, Status, CancelSerializer (+22 more)

### Community 90 - "chart.tsx"
Cohesion: 0.22
Nodes (12): recharts@^2.15.4, ChartConfig, ChartContainer, ChartContext, ChartContextProps, ChartLegendContent, ChartStyle(), ChartTooltipContent (+4 more)

### Community 91 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowJs, baseUrl, noImplicitAny, noUnusedLocals, noUnusedParameters, paths, skipLibCheck (+3 more)

### Community 92 - "Blastup WhatsApp server (kalpintelligence/Blastup)"
Cohesion: 0.22
Nodes (8): mongo service (mongo:7), redis service (redis:7-alpine), whatsapp service (Blastup server), lkms-whatsapp-sender service, WhatsApp opt-outs, send_whatsapp --loop sender, Blastup WhatsApp server (kalpintelligence/Blastup), robots.txt disallow all

### Community 93 - "VPS deployment guide (Ubuntu 24.04)"
Cohesion: 0.22
Nodes (7): manage.py backup, lkms-backup.timer (nightly 02:30), manage.py restore_backup, Read-only GitHub deploy key, Gunicorn lkms-web service, Nginx web server + Let's Encrypt HTTPS, VPS deployment guide (Ubuntu 24.04)

### Community 94 - "core/models.py"
Cohesion: 0.14
Nodes (6): AuditLogAdmin, SchoolProfileAdmin, AuditLog, Meta, test_audit_entries_cannot_be_edited(), test_only_admin_can_change_school_settings()

### Community 95 - "SchoolProfileSerializer"
Cohesion: 0.21
Nodes (3): SchoolProfileSerializer, Meta, SchoolProfileView

### Community 96 - "run"
Cohesion: 0.12
Nodes (8): attach_photos(), _create_student(), _index_of(), photos_from_zip(), prepare_photo(), run(), StudentImportView, StudentPhotoImportView

### Community 97 - "widget.js"
Cohesion: 0.24
Nodes (3): addMessage(), buildLeadForm(), setOpen()

### Community 98 - "conftest.py"
Cohesion: 0.13
Nodes (11): application_data(), client_for(), _isolated(), public(), school(), section(), seeded(), marked() (+3 more)

### Community 99 - "LKMS school management system"
Cohesion: 0.28
Nodes (7): postgres service (postgres:16), LKMS build plan (5 phases), Frontend SPA HTML shell (root + main.tsx), acharya base repository (frankmathewsajan/acharya), Django + DRF backend, LKMS school management system, React + TypeScript + Vite frontend

### Community 100 - "UPI QR payment with staff verification"
Cohesion: 0.22
Nodes (8): Acharya Multi-School Management System, Category-Based Fee Management, Multi-School Admission Workflow, Role-Based Dashboards, lkms-fee-reminders.timer (10:00 daily), Signed pay link (/pay/<token>), send_fee_reminders command, Parent portal

### Community 101 - "Invoice and receipt numbering"
Cohesion: 0.22
Nodes (9): TC number format, Transfer certificate (TC), Concession, Fee head, Installment, Invoice and receipt numbering, Role permissions (core/permissions.py), Principal/admin dashboard (+1 more)

### Community 102 - "navigation-menu.tsx"
Cohesion: 0.24
Nodes (9): @radix-ui/react-navigation-menu@^1.2.13, NavigationMenu, NavigationMenuContent, NavigationMenuIndicator, NavigationMenuList, NavigationMenuTrigger, navigationMenuTriggerStyle, NavigationMenuViewport (+1 more)

### Community 103 - "migrate-safemode.ts"
Cohesion: 0.23
Nodes (9): dotenv, ILog, Log, LogCategory, LogLevel, logSchema, IS_EXECUTE, localEnv (+1 more)

### Community 104 - "WhatsApp alerts"
Cohesion: 0.29
Nodes (7): JWT Authentication, School-wide CSV reports, Daily attendance register, Notices, Teacher portal (My classes), Timetable and bell times, WhatsApp alerts

### Community 105 - "Admission workflow (submitted to admitted)"
Cohesion: 0.32
Nodes (6): Admission (S.R.) number, Admission workflow (submitted to admitted), Audit log, Public admissions API (apply/track/documents), Bulk student import (import_students), Sample .xlsx template

### Community 106 - "AcademicSession"
Cohesion: 0.18
Nodes (6): AcademicSession, Meta, check_date(), parse_date(), session_name(), show_date()

### Community 108 - "drawer.tsx"
Cohesion: 0.22
Nodes (8): vaul@^0.9.9, DrawerContent, DrawerDescription, DrawerFooter(), DrawerHeader(), DrawerOverlay, DrawerTitle, vaul

### Community 109 - "Board/school format checklist"
Cohesion: 0.38
Nodes (7): Board/school format checklist, Co-scholastic areas (CO_SCHOLASTIC_AREAS), Grade scale placeholder, RBSE / Shala Darpan (Rajasthan board), Exam term, Report card, Tests and marks

### Community 113 - "admission_options"
Cohesion: 0.33
Nodes (3): admission_options(), my_sections(), my_timetable()

### Community 115 - "Setup wizard (deploy/setup_wizard.py)"
Cohesion: 0.70
Nodes (5): Answers file (school.json), manage.py setup_school, Setup wizard (deploy/setup_wizard.py), Green Valley sample CBSE school answers, Lotus Kids School answers

### Community 116 - "os"
Cohesion: 0.13
Nodes (7): env_bool(), env_list(), chown(), create_folders(), install(), save_env(), stage_answers()

### Community 118 - "OptOut"
Cohesion: 0.28
Nodes (4): OptOutAdmin, OutgoingMessageAdmin, OptOut, Meta

### Community 120 - "academics/admin.py"
Cohesion: 0.43
Nodes (6): AcademicSessionAdmin, EnrollmentAdmin, SchoolClassAdmin, SectionAdmin, TeachingAssignmentAdmin, TimetableEntryAdmin

### Community 121 - "django_apps"
Cohesion: 0.05
Nodes (13): AcademicsConfig, AdmissionsConfig, AssessmentsConfig, AttendanceConfig, CertificatesConfig, CoreConfig, ExamsConfig, FeesConfig (+5 more)

### Community 122 - "backup_status"
Cohesion: 0.25
Nodes (4): status(), backup_status(), BackupStatusSerializer, _backups()

### Community 123 - "assessments/tests.py"
Cohesion: 0.48
Nodes (5): create_test(), test_marks_above_maximum_are_refused(), test_subject_teacher_enters_and_publishes_marks(), test_teacher_cannot_create_tests_for_subjects_they_do_not_teach(), test_teachers_only_see_their_own_subjects()

### Community 124 - "UpiSubmission"
Cohesion: 0.33
Nodes (5): UpiSubmission, Meta, Status, submit(), _utr_taken()

### Community 125 - "OutgoingMessageSerializer"
Cohesion: 0.33
Nodes (4): retry(), OutgoingMessageSerializer, Meta, OutgoingMessageViewSet

### Community 126 - "input-otp.tsx"
Cohesion: 0.29
Nodes (6): input-otp@^1.4.2, InputOTP, InputOTPGroup, InputOTPSeparator, InputOTPSlot, input-otp

### Community 127 - "SafeModeTier"
Cohesion: 0.38
Nodes (5): defaultState(), PhoneState, todayUtc(), SafeModeTier, Recommendation

### Community 128 - "InvoiceListSerializer"
Cohesion: 0.40
Nodes (3): InvoiceListSerializer, Meta, DefaultersView

### Community 129 - ".periods"
Cohesion: 0.50
Nodes (3): bell_times(), check_time(), parse_time()

### Community 134 - "Lotus Kids School Fee UPI QR Code (example)"
Cohesion: 1.00
Nodes (3): Lotus Kids School Fee UPI QR Code (example), Lotus Kids Education Society (UPI merchant), UPI Scan & Pay Fee Payment

### Community 165 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, dev, format, lint, seed, start, test

## Knowledge Gaps
- **16 isolated node(s):** `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data`, `TC number format`, `Concession` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1051 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `lib/types.ts`, `cn`, `App.tsx`, `class-variance-authority`, `frontend/package.json`, `utils.ts`, `labels.ts`, `Button`, `ErrorNote`, `Setup.tsx`, `toast.tsx`, `form.tsx`, `lucide-react`, `pagination.tsx`, `HeroScene.tsx`, `command.tsx`, `api.ts`, `carousel.tsx`, `chart.tsx`, `navigation-menu.tsx`, `drawer.tsx`, `input-otp.tsx`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `lib/types.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.04375951293759513 - nodes in this community are weakly interconnected._
- **Should `whatsapp.service.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.06570048309178744 - nodes in this community are weakly interconnected._
- **Should `exams/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05683060109289618 - nodes in this community are weakly interconnected._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.03838383838383838 - nodes in this community are weakly interconnected._
- **Should `App.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.0679563492063492 - nodes in this community are weakly interconnected._