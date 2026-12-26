# Graph Report - LKMS  (2026-12-26)

## Corpus Check
- 459 files · ~169,575 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 5, .service 4, .example 3)

## Summary
- 3812 nodes · 10639 edges · 168 communities (114 shown, 54 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 773 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e0292f14`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- lib/types.ts
- whatsapp.service.ts
- ExamTermViewSet
- cn
- Home.tsx
- SchoolProfile
- app.ts
- AttendanceRecord
- django_db
- sidebar.tsx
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
- MeSerializer
- portal/views.py
- Invoice
- Enrollment
- bulk_import.py
- Input
- AdmissionApplication
- toast
- fees/views.py
- campaign.service.ts
- as_api_errors
- exams/pdf.py
- Setup.tsx
- undo
- report_table
- campaign.service.ts
- ISafeModeStore
- Concessions.tsx
- dependencies
- fees/services.py
- Message.ts
- PrivateStorage
- OutgoingMessage
- toast.tsx
- form.tsx
- RedisSafeModeStore
- test_promotion.py
- as_user
- PeriodSlot
- pagination.tsx
- reminder.service.ts
- Student
- devDependencies
- MemorySafeModeStore
- NoticeViewSet
- message.service.ts
- useAuth
- Section
- HeroScene.tsx
- safemode/index.ts
- User
- compilerOptions
- compilerOptions
- templates.py
- portal/tests.py
- command.tsx
- Button
- tables.py
- fees/admin.py
- test_setup_school.py
- outbox.py
- StaffUserViewSet
- django_core_management_base
- components.json
- compilerOptions
- StudentViewSet
- TransferCertificateViewSet
- whatsapp.py
- carousel.tsx
- pytest
- academics/admin.py
- test_setup_wizard.py
- parent_login.py
- core/tests.py
- test_captcha.py
- certificates/tests.py
- chart.tsx
- compilerOptions
- Blastup WhatsApp server (kalpintelligence/Blastup)
- VPS deployment guide (Ubuntu 24.04)
- core/models.py
- SchoolProfileSerializer
- users/serializers.py
- widget.js
- Notice
- LKMS school management system
- UPI QR payment with staff verification
- Invoice and receipt numbering
- ParentCodeRequestSerializer
- migrate-safemode.ts
- WhatsApp alerts
- Admission workflow (submitted to admitted)
- AcademicSession
- AuditLog
- test_rate_limits.py
- Board/school format checklist
- authentication.py
- FeeAmountViewSet
- scripts
- ChangePasswordSerializer
- _FakeBlastup
- Setup wizard (deploy/setup_wizard.py)
- os
- manage.py
- OptOut
- StaffUserSerializer
- ParentCodeVerifyView
- django_apps
- list_backups
- OutgoingMessageSerializer
- SafeModeTier
- Lotus Kids School Fee UPI QR Code (example)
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
2. `Button` - 118 edges
3. `react` - 87 edges
4. `ErrorNote()` - 87 edges
5. `Input` - 82 edges
6. `SchoolProfile` - 75 edges
7. `Enrollment` - 68 edges
8. `record()` - 67 edges
9. `Panel()` - 66 edges
10. `Section` - 59 edges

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

## Communities (168 total, 54 thin omitted)

### Community 0 - "lib/types.ts"
Cohesion: 0.04
Nodes (81): BadgeProps, badgeVariants, describeError(), fetchFileUrl(), onSignedOut(), readRefresh(), refreshAccess(), request() (+73 more)

### Community 1 - "whatsapp.service.ts"
Cohesion: 0.06
Nodes (45): @whiskeysockets/baileys, @whiskeysockets/baileys@^6.7.16, createCampaign(), deleteSession(), logout(), Chat, Chatbot, chatbotRuleSchema (+37 more)

### Community 2 - "ExamTermViewSet"
Cohesion: 0.10
Nodes (11): summary_row(), ExamTermSerializer, Meta, GradeBandSerializer, Meta, RemarkRowSerializer, ResultRowSerializer, ResultSheetSerializer (+3 more)

### Community 3 - "cn"
Cohesion: 0.04
Nodes (77): lucide-react@^0.462.0, navClass(), navClass(), AccordionContent, AccordionItem, AccordionTrigger, Avatar, AvatarFallback (+69 more)

### Community 4 - "Home.tsx"
Cohesion: 0.12
Nodes (25): canRun3D(), Hero3D(), HeroFallback(), cube(), HeroScene, PhotoReel(), ReelButton(), DialogTitle (+17 more)

### Community 5 - "SchoolProfile"
Cohesion: 0.04
Nodes (39): _answer_hash(), enabled(), new_challenge(), _picture(), require(), _use_once(), verify_answer(), Command (+31 more)

### Community 6 - "app.ts"
Cohesion: 0.08
Nodes (36): express, @hapi/boom, authenticate(), AuthRequest, requireAdmin(), ApiError, errorHandler(), notFoundHandler() (+28 more)

### Community 7 - "AttendanceRecord"
Cohesion: 0.14
Nodes (13): AttendanceRecord, Meta, Status, AttendanceMarkSerializer, AttendanceRowSerializer, MonthSummaryRowSerializer, SheetQuerySerializer, SheetRowSerializer (+5 more)

### Community 8 - "django_db"
Cohesion: 0.04
Nodes (38): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+30 more)

### Community 9 - "sidebar.tsx"
Cohesion: 0.05
Nodes (42): @radix-ui/react-separator@^1.1.7, @radix-ui/react-tooltip@^1.2.7, Separator, SheetContent, SheetContentProps, SheetDescription, SheetFooter(), SheetHeader() (+34 more)

### Community 10 - "admissions/views.py"
Cohesion: 0.03
Nodes (65): AdmissionApplicationAdmin, DocumentInline, DocumentTypeAdmin, HistoryInline, ApplicationDocument, Meta, Verification, ApplicationStatusChange (+57 more)

### Community 11 - "frontend/package.json"
Cohesion: 0.02
Nodes (127): dependencies, axios@^1.12.1, cmdk@^1.1.1, date-fns@^3.6.0, embla-carousel-react@^8.6.0, fflate@^0.8.2, @hookform/resolvers@^3.10.0, input-otp@^1.4.2 (+119 more)

### Community 12 - "setup_school.py"
Cohesion: 0.09
Nodes (24): current_session_dates(), Answers, ask(), ask_yes(), bell_times(), check_amount(), check_colour(), check_date() (+16 more)

### Community 13 - "core/backup.py"
Cohesion: 0.14
Nodes (16): backup_dir(), BackupError, check(), create_backup(), _db(), _dump_database(), _last_migrations(), _pg_env() (+8 more)

### Community 14 - "AssessmentViewSet"
Cohesion: 0.16
Nodes (8): AssessmentSerializer, Meta, MarkRowSerializer, MarkSheetRowSerializer, MarkSheetSerializer, SaveMarksSerializer, AssessmentViewSet, roster()

### Community 15 - "utils.ts"
Cohesion: 0.08
Nodes (23): class-variance-authority@^0.7.1, clsx@^2.1.1, HoverCardContent, NavigationMenu, NavigationMenuContent, NavigationMenuIndicator, NavigationMenuList, NavigationMenuTrigger (+15 more)

### Community 16 - "admissions/tests.py"
Cohesion: 0.16
Nodes (25): apply(), approved_application(), test_aadhaar_is_masked_for_office_staff(), test_admit_checks_section_class_and_capacity(), test_admit_creates_student_guardians_and_enrollment(), test_application_numbers_are_sequential(), test_approval_waits_for_verified_documents(), test_decided_application_cannot_be_edited_or_receive_documents() (+17 more)

### Community 17 - "react"
Cohesion: 0.08
Nodes (44): CaptchaGate(), Challenge, ACCEPT, DocumentUploader(), Props, UploadedState, Field(), FieldProps (+36 more)

### Community 18 - "labels.ts"
Cohesion: 0.08
Nodes (36): INVOICE_STYLE, STATUS_STYLE, StatusBadge(), VERIFICATION_ICON, VERIFICATION_STYLE, BLOOD_GROUPS, CATEGORIES, ENROLLMENT_STATUS_LABELS (+28 more)

### Community 19 - "whatsapp"
Cohesion: 0.05
Nodes (37): context, dockerfile, MONGODB_URI, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, REDIS_URL, interval (+29 more)

### Community 20 - "setup_wizard.py"
Cohesion: 0.08
Nodes (28): ask(), ask_settings(), ask_yes(), backend_values(), check_absolute(), check_db_name(), check_domain(), check_email() (+20 more)

### Community 21 - "chatbot.controller.ts"
Cohesion: 0.07
Nodes (32): handleWidgetMessage(), replyToLead(), updateChatbot(), testKnowledgeQuery(), ChatbotKnowledge, chatbotKnowledgeSchema, IChatbotKnowledge, ChatbotLead (+24 more)

### Community 22 - "env.ts"
Cohesion: 0.04
Nodes (74): jsonwebtoken, createApp(), attemptConnection(), connectDatabase(), disconnectDatabase(), env, Env, envSchema (+66 more)

### Community 23 - "server/package.json"
Cohesion: 0.11
Nodes (18): cors, helmet, qrcode, @types/qrcode, @types/uuid, author, cors@^2.8.5, helmet@^7.1.0 (+10 more)

### Community 24 - "MeSerializer"
Cohesion: 0.18
Nodes (6): LoginSerializer, MeSerializer, Meta, LoginView, MeView, tokens_for()

### Community 25 - "portal/views.py"
Cohesion: 0.10
Nodes (31): report_cards_pdf(), pdf_download(), pdf_response(), AlertsPreferenceSerializer, ParentNoticeSerializer, Meta, parent_notices(), AttendanceDaySerializer (+23 more)

### Community 26 - "Invoice"
Cohesion: 0.10
Nodes (35): FeeHead, Meta, Invoice, Meta, Status, class1(), current(), frontend_url() (+27 more)

### Community 27 - "Enrollment"
Cohesion: 0.05
Nodes (40): Enrollment, Meta, Status, Subject, Meta, TeachingAssignment, Meta, TimetableEntry (+32 more)

### Community 28 - "bulk_import.py"
Cohesion: 0.06
Nodes (35): _aadhaar(), attach_photos(), check(), fail(), take(), _choice(), _class_lookup(), Column (+27 more)

### Community 29 - "Input"
Cohesion: 0.14
Nodes (39): InvoiceBadge(), Input, Table, TableBody, TableCaption, TableCell, TableFooter, TableHead (+31 more)

### Community 30 - "AdmissionApplication"
Cohesion: 0.17
Nodes (5): AdmissionApplication, Meta, Status, test_form_filled_by_a_bot_is_refused(), student()

### Community 31 - "toast"
Cohesion: 0.11
Nodes (24): Action, ActionType, actionTypes, addToRemoveQueue(), dispatch(), genId(), listeners, memoryState (+16 more)

### Community 32 - "fees/views.py"
Cohesion: 0.06
Nodes (35): Payment, Meta, Mode, Status, UpiSubmission, Meta, Status, ApproveUpiSerializer (+27 more)

### Community 33 - "campaign.service.ts"
Cohesion: 0.08
Nodes (34): mongoose, deleteCampaign(), getCampaign(), reCampaign(), Campaign, campaignSchema, ICampaign, ICampaignButton (+26 more)

### Community 34 - "as_api_errors"
Cohesion: 0.08
Nodes (19): ConcessionSerializer, Meta, DecisionSerializer, InvoiceDetailSerializer, Meta, InvoiceListSerializer, Meta, PaymentSerializer (+11 more)

### Community 35 - "exams/pdf.py"
Cohesion: 0.18
Nodes (8): _d(), tc_pdf(), draw_report_card(), grid_row(), _fit(), receipt_pdf(), total(), _rupees()

### Community 36 - "Setup.tsx"
Cohesion: 0.09
Nodes (36): NativeSelect(), ALL, sectionLabel(), useSections(), useSessions(), formatTime(), WEEKDAYS, PeriodSlot (+28 more)

### Community 37 - "undo"
Cohesion: 0.12
Nodes (11): check_sessions(), copy_sections(), overview(), pass_out_problem(), promote(), undo(), CopySectionsView, _PromotionBase (+3 more)

### Community 38 - "report_table"
Cohesion: 0.47
Nodes (3): _plain(), report_list(), report_table()

### Community 39 - "campaign.service.ts"
Cohesion: 0.07
Nodes (41): getCampaignLogs(), listCampaigns(), deleteMessage(), getChat(), getChats(), getMessages(), markRead(), listLeads() (+33 more)

### Community 40 - "ISafeModeStore"
Cohesion: 0.12
Nodes (5): createSafeModeRouter(), SafeModeManager, ISafeModeStore, wrapBaileysSocket(), main()

### Community 41 - "Concessions.tsx"
Cohesion: 0.16
Nodes (17): CONCESSION_STATUS_LABELS, formatMoney(), AcademicSession, Concession, FeeHead, PayPage, PublicInvoice, base() (+9 more)

### Community 42 - "dependencies"
Cohesion: 0.07
Nodes (30): bcryptjs, cookie-parser, express-mongo-sanitize, express-rate-limit, hpp, ioredis, pino, sharp (+22 more)

### Community 43 - "fees/services.py"
Cohesion: 0.07
Nodes (23): record(), Counter, GalleryViewSet, GradeBandViewSet, Concession, Kind, Meta, Status (+15 more)

### Community 44 - "Message.ts"
Cohesion: 0.13
Nodes (16): uploadChatTraining(), AITrainingMessage, schema, IMessage, Message, messageSchema, MessageStatus, MessageType (+8 more)

### Community 46 - "OutgoingMessage"
Cohesion: 0.10
Nodes (28): OutgoingMessage, Kind, Meta, Status, send_due(), sent_in_last_minute(), _alerts(), request_code() (+20 more)

### Community 47 - "toast.tsx"
Cohesion: 0.27
Nodes (11): Toast, ToastAction, ToastActionElement, ToastClose, ToastDescription, ToastProps, ToastTitle, toastVariants (+3 more)

### Community 48 - "form.tsx"
Cohesion: 0.16
Nodes (15): @radix-ui/react-slot@^1.2.3, FormControl, FormDescription, FormFieldContext, FormFieldContextValue, FormItem, FormItemContext, FormItemContextValue (+7 more)

### Community 50 - "test_promotion.py"
Cohesion: 0.17
Nodes (17): final_class(), send(), test_a_student_cannot_be_moved_twice(), test_capacity_is_respected(), test_copy_sections_keeps_existing_ones(), test_nothing_is_saved_when_one_row_is_wrong(), test_old_session_registers_still_list_promoted_children(), test_only_managers_can_promote() (+9 more)

### Community 51 - "as_user"
Cohesion: 0.10
Nodes (29): create_test(), test_marks_above_maximum_are_refused(), test_subject_teacher_enters_and_publishes_marks(), test_teacher_cannot_create_tests_for_subjects_they_do_not_teach(), test_teachers_only_see_their_own_subjects(), payload(), school_day(), test_class_teacher_marks_and_corrects_attendance() (+21 more)

### Community 52 - "PeriodSlot"
Cohesion: 0.20
Nodes (5): PeriodSlot, Meta, test_only_one_current_session(), test_teacher_sees_only_own_sections_and_timetable(), test_timetable_refuses_a_teacher_in_two_places_at_once()

### Community 53 - "pagination.tsx"
Cohesion: 0.11
Nodes (20): AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter(), AlertDialogHeader(), AlertDialogOverlay, AlertDialogTitle (+12 more)

### Community 54 - "reminder.service.ts"
Cohesion: 0.15
Nodes (27): cancel(), update(), Contact, cancelTask(), createReminderFromMessage(), createSendMessage(), deliveryJid(), directPhoneContact() (+19 more)

### Community 55 - "Student"
Cohesion: 0.18
Nodes (20): Student, Meta, Status, admin(), jpeg(), photo_zip(), row(), sheet() (+12 more)

### Community 56 - "devDependencies"
Cohesion: 0.07
Nodes (29): jest, ts-node, @types/cors, @types/express, @types/hpp, @types/jest, @types/multer, @types/swagger-jsdoc (+21 more)

### Community 59 - "message.service.ts"
Cohesion: 0.08
Nodes (39): multer, multer@^1.4.5-lts.1, fileFilter(), sendAudio(), sendButton(), sendDocument(), sendImage(), sendSlider() (+31 more)

### Community 60 - "useAuth"
Cohesion: 0.23
Nodes (16): PublicLayout(), SchoolName(), StaffHome(), StaffLayout(), apiUrl(), useAuth(), applyColour(), applyRememberedBranding() (+8 more)

### Community 61 - "Section"
Cohesion: 0.06
Nodes (25): Section, Meta, _Pair, PromoteSerializer, PromotionRowSerializer, PromotionStudentSerializer, TargetSectionSerializer, UndoPromotionSerializer (+17 more)

### Community 62 - "HeroScene.tsx"
Cohesion: 0.18
Nodes (14): blockFace(), build(), block(), draw(), loop(), plastic(), resize(), tex() (+6 more)

### Community 63 - "safemode/index.ts"
Cohesion: 0.25
Nodes (12): safeModeErrorHandler(), SafeModeError, SafeModeErrorCode, computeNextTier(), getTierConfig(), LINK_REGEX, SENDING_WINDOW_END_UTC, SENDING_WINDOW_START_UTC (+4 more)

### Community 64 - "User"
Cohesion: 0.11
Nodes (17): application_data(), client_for(), _client(), _isolated(), make_user(), public(), section(), seeded() (+9 more)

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
Cohesion: 0.08
Nodes (21): AssessmentAdmin, MarkInline, Assessment, Meta, Mark, Meta, code_from_log(), sign_in() (+13 more)

### Community 69 - "command.tsx"
Cohesion: 0.13
Nodes (17): @radix-ui/react-dialog@^1.1.14, Command, CommandDialog(), CommandDialogProps, CommandEmpty, CommandGroup, CommandInput, CommandItem (+9 more)

### Community 70 - "Button"
Cohesion: 0.08
Nodes (49): App(), queryClient, OneTimeSecret(), ErrorNote(), Panel(), TimetableGrid(), Badge(), Button (+41 more)

### Community 71 - "tables.py"
Cohesion: 0.08
Nodes (28): _results(), bands(), grade_for(), percent(), ExamTerm, Meta, ReportCardEntry, Meta (+20 more)

### Community 72 - "fees/admin.py"
Cohesion: 0.12
Nodes (15): ConcessionAdmin, FeeAmountInline, FeeHeadAdmin, InstallmentAdmin, InvoiceAdmin, LineInline, PaymentAdmin, PaymentInline (+7 more)

### Community 73 - "test_setup_school.py"
Cohesion: 0.08
Nodes (19): SchoolClass, Meta, Person, run(), test_accept_defaults_stops_at_a_missing_answer(), test_green_valley_from_its_answers_file_without_questions(), test_lotus_kids_interactively(), test_replaces_placeholder_classes_and_fees() (+11 more)

### Community 74 - "outbox.py"
Cohesion: 0.12
Nodes (9): Command, due_messages(), expire_stale(), _failed(), in_quiet_hours(), queue(), _redact(), send_one() (+1 more)

### Community 77 - "components.json"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 78 - "compilerOptions"
Cohesion: 0.12
Nodes (15): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+7 more)

### Community 79 - "StudentViewSet"
Cohesion: 0.18
Nodes (3): StudentListSerializer, Meta, StudentViewSet

### Community 80 - "TransferCertificateViewSet"
Cohesion: 0.16
Nodes (5): CancelSerializer, IssueSerializer, TransferCertificateSerializer, Meta, TransferCertificateViewSet

### Community 81 - "whatsapp.py"
Cohesion: 0.13
Nodes (11): summary(), WhatsAppStatusSerializer, test_http_client_talks_to_the_blastup_api(), qr_view(), reconnect_view(), status_view(), _call(), qr_code() (+3 more)

### Community 82 - "carousel.tsx"
Cohesion: 0.17
Nodes (13): Carousel, CarouselApi, CarouselContent, CarouselContext, CarouselContextProps, CarouselItem, CarouselNext, CarouselOptions (+5 more)

### Community 83 - "pytest"
Cohesion: 0.14
Nodes (10): prune(), to_keep(), Migration, test_backup_command_and_check_only_restore(), test_damaged_backup_is_refused(), test_offsite_copy_command(), test_prune_deletes_old_backups(), test_retention_keeps_daily_weekly_and_monthly() (+2 more)

### Community 84 - "academics/admin.py"
Cohesion: 0.11
Nodes (11): AcademicSessionAdmin, EnrollmentAdmin, SchoolClassAdmin, SectionAdmin, TeachingAssignmentAdmin, TimetableEntryAdmin, AttendanceRecordAdmin, GuardianAdmin (+3 more)

### Community 85 - "test_setup_wizard.py"
Cohesion: 0.19
Nodes (8): answer(), repo(), test_dry_run_as_root_only_shows_commands(), test_first_run_writes_settings(), test_not_saving_changes_nothing(), test_running_again_keeps_secrets_and_other_settings(), test_school_answers_file_suggests_the_answers(), wizard()

### Community 86 - "parent_login.py"
Cohesion: 0.19
Nodes (9): Guardian, Meta, children_for_phone(), has_children(), _hash(), _new_code(), parent_user(), request_code() (+1 more)

### Community 87 - "core/tests.py"
Cohesion: 0.22
Nodes (11): png_file(), test_admin_sets_logo_qr_and_colour(), test_audit_entries_cannot_be_edited(), test_gallery_admin_adds_photos_everyone_sees_them(), test_health_and_public_school(), test_map_and_social_links_are_public(), test_only_admin_can_change_school_settings(), test_printed_documents_carry_the_logo() (+3 more)

### Community 88 - "test_captcha.py"
Cohesion: 0.20
Nodes (3): readable(), solve(), test_application_needs_a_pass_used_once()

### Community 89 - "certificates/tests.py"
Cohesion: 0.13
Nodes (14): TransferCertificateAdmin, TransferCertificate, Meta, Status, request_tc(), test_date_of_birth_in_words(), test_office_can_withdraw_a_request_but_not_an_issued_tc(), test_office_requests_and_principal_issues() (+6 more)

### Community 90 - "chart.tsx"
Cohesion: 0.27
Nodes (10): ChartConfig, ChartContainer, ChartContext, ChartContextProps, ChartLegendContent, ChartStyle(), ChartTooltipContent, getPayloadConfigFromPayload() (+2 more)

### Community 91 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, allowJs, baseUrl, noImplicitAny, noUnusedLocals, noUnusedParameters, paths, skipLibCheck (+3 more)

### Community 92 - "Blastup WhatsApp server (kalpintelligence/Blastup)"
Cohesion: 0.22
Nodes (8): mongo service (mongo:7), redis service (redis:7-alpine), whatsapp service (Blastup server), lkms-whatsapp-sender service, WhatsApp opt-outs, send_whatsapp --loop sender, Blastup WhatsApp server (kalpintelligence/Blastup), robots.txt disallow all

### Community 93 - "VPS deployment guide (Ubuntu 24.04)"
Cohesion: 0.22
Nodes (7): manage.py backup, lkms-backup.timer (nightly 02:30), manage.py restore_backup, Read-only GitHub deploy key, Gunicorn lkms-web service, Nginx web server + Let's Encrypt HTTPS, VPS deployment guide (Ubuntu 24.04)

### Community 95 - "SchoolProfileSerializer"
Cohesion: 0.21
Nodes (3): SchoolProfileSerializer, Meta, SchoolProfileView

### Community 96 - "users/serializers.py"
Cohesion: 0.17
Nodes (6): normalise_mobile(), IssuedCodeSerializer, _mobile(), PermissionMatrixSerializer, TemporaryPasswordSerializer, TokenPairSerializer

### Community 97 - "widget.js"
Cohesion: 0.24
Nodes (3): addMessage(), buildLeadForm(), setOpen()

### Community 98 - "Notice"
Cohesion: 0.17
Nodes (6): NoticeAdmin, Notice, Audience, Meta, test_teacher_cannot_edit_someone_elses_notice(), test_teacher_posts_only_to_parents_of_own_sections()

### Community 99 - "LKMS school management system"
Cohesion: 0.28
Nodes (7): postgres service (postgres:16), LKMS build plan (5 phases), Frontend SPA HTML shell (root + main.tsx), acharya base repository (frankmathewsajan/acharya), Django + DRF backend, LKMS school management system, React + TypeScript + Vite frontend

### Community 100 - "UPI QR payment with staff verification"
Cohesion: 0.22
Nodes (8): Acharya Multi-School Management System, Category-Based Fee Management, Multi-School Admission Workflow, Role-Based Dashboards, lkms-fee-reminders.timer (10:00 daily), Signed pay link (/pay/<token>), send_fee_reminders command, Parent portal

### Community 101 - "Invoice and receipt numbering"
Cohesion: 0.22
Nodes (9): TC number format, Transfer certificate (TC), Concession, Fee head, Installment, Invoice and receipt numbering, Role permissions (core/permissions.py), Principal/admin dashboard (+1 more)

### Community 102 - "ParentCodeRequestSerializer"
Cohesion: 0.21
Nodes (5): issue_code(), ParentCodeRequestSerializer, IssueParentCodeView, LogoutView, ParentCodeRequestView

### Community 103 - "migrate-safemode.ts"
Cohesion: 0.12
Nodes (14): dotenv, getQR(), getStatus(), InstanceStatus, IWhatsAppInstance, WhatsAppInstance, whatsAppInstanceSchema, router (+6 more)

### Community 104 - "WhatsApp alerts"
Cohesion: 0.29
Nodes (7): JWT Authentication, School-wide CSV reports, Daily attendance register, Notices, Teacher portal (My classes), Timetable and bell times, WhatsApp alerts

### Community 105 - "Admission workflow (submitted to admitted)"
Cohesion: 0.32
Nodes (6): Admission (S.R.) number, Admission workflow (submitted to admitted), Audit log, Public admissions API (apply/track/documents), Bulk student import (import_students), Sample .xlsx template

### Community 106 - "AcademicSession"
Cohesion: 0.12
Nodes (12): AcademicSession, Meta, CopySectionsSerializer, test_tc_after_early_promotion(), cancel(), DuesOutstanding, _enrollments_from_now(), fees_due() (+4 more)

### Community 107 - "AuditLog"
Cohesion: 0.14
Nodes (6): AuditLog, Meta, AuditLogSerializer, Meta, AuditLogViewSet, test_viewing_a_student_is_audited_and_aadhaar_masked()

### Community 108 - "test_rate_limits.py"
Cohesion: 0.25
Nodes (6): client_ip(), attempts(), test_audit_address_is_the_one_our_proxy_saw(), test_changing_the_forwarded_header_does_not_reset_the_login_limit(), test_different_visitors_have_their_own_limit(), test_limit_counts_are_kept_in_the_database()

### Community 109 - "Board/school format checklist"
Cohesion: 0.38
Nodes (7): Board/school format checklist, Co-scholastic areas (CO_SCHOLASTIC_AREAS), Grade scale placeholder, RBSE / Shala Darpan (Rajasthan board), Exam term, Report card, Tests and marks

### Community 111 - "FeeAmountViewSet"
Cohesion: 0.38
Nodes (4): FeeAmountBulkSerializer, FeeAmountSerializer, Meta, FeeAmountViewSet

### Community 112 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, build:dev, dev, lint, preview, typecheck

### Community 115 - "Setup wizard (deploy/setup_wizard.py)"
Cohesion: 0.70
Nodes (5): Answers file (school.json), manage.py setup_school, Setup wizard (deploy/setup_wizard.py), Green Valley sample CBSE school answers, Lotus Kids School answers

### Community 116 - "os"
Cohesion: 0.13
Nodes (7): env_bool(), env_list(), chown(), create_folders(), install(), save_env(), stage_answers()

### Community 118 - "OptOut"
Cohesion: 0.19
Nodes (7): OptOutAdmin, OutgoingMessageAdmin, OptOut, Meta, OptOutSerializer, Meta, QrSerializer

### Community 121 - "django_apps"
Cohesion: 0.05
Nodes (13): AcademicsConfig, AdmissionsConfig, AssessmentsConfig, AttendanceConfig, CertificatesConfig, CoreConfig, ExamsConfig, FeesConfig (+5 more)

### Community 122 - "list_backups"
Cohesion: 0.20
Nodes (5): list_backups(), _stamp(), status(), backup_status(), BackupStatusSerializer

### Community 125 - "OutgoingMessageSerializer"
Cohesion: 0.33
Nodes (4): retry(), OutgoingMessageSerializer, Meta, OutgoingMessageViewSet

### Community 127 - "SafeModeTier"
Cohesion: 0.47
Nodes (5): defaultState(), PhoneState, todayUtc(), SafeModeTier, Recommendation

### Community 134 - "Lotus Kids School Fee UPI QR Code (example)"
Cohesion: 1.00
Nodes (3): Lotus Kids School Fee UPI QR Code (example), Lotus Kids Education Society (UPI merchant), UPI Scan & Pay Fee Payment

### Community 165 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, dev, format, lint, seed, start, test

## Knowledge Gaps
- **16 isolated node(s):** `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data`, `TC number format`, `Concession` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1119 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **54 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `lib/types.ts`, `cn`, `Home.tsx`, `sidebar.tsx`, `frontend/package.json`, `utils.ts`, `labels.ts`, `Input`, `toast`, `Setup.tsx`, `Concessions.tsx`, `toast.tsx`, `form.tsx`, `pagination.tsx`, `useAuth`, `HeroScene.tsx`, `command.tsx`, `Button`, `carousel.tsx`, `chart.tsx`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `lib/types.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.04070201643017177 - nodes in this community are weakly interconnected._
- **Should `whatsapp.service.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.058823529411764705 - nodes in this community are weakly interconnected._
- **Should `ExamTermViewSet` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.04151404151404151 - nodes in this community are weakly interconnected._
- **Should `Home.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11895161290322581 - nodes in this community are weakly interconnected._