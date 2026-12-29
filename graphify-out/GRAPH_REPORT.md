# Graph Report - LKMS  (2026-12-29)

## Corpus Check
- 591 files · ~205,694 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 5, .service 5, .example 3)

## Summary
- 4760 nodes · 13821 edges · 218 communities (142 shown, 76 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 1044 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b4ba6dfa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- lib/types.ts
- whatsapp.service.ts
- ExamTermViewSet
- cn
- command.tsx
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
- Field
- rte/views.py
- whatsapp
- setup_wizard.py
- chatbot.controller.ts
- env.ts
- Button
- users/views.py
- portal/views.py
- Invoice
- Section
- bulk_import.py
- Input
- AcademicSession
- toast
- ChildDetail.tsx
- whatsapp-builder.service.ts
- fees/views.py
- certificates/services.py
- leave.py
- undo
- tables.py
- campaign.service.ts
- ISafeModeStore
- labels.ts
- server/package.json
- fees/services.py
- openai-assistant.service.ts
- PrivateStorage
- OutgoingMessage
- toast.tsx
- form.tsx
- RedisSafeModeStore
- auth.controller.ts
- as_user
- PeriodSlot
- lucide-react
- reminder.service.ts
- Student
- StaffMember
- MemorySafeModeStore
- staffing/services.py
- message.service.ts
- App.tsx
- exams/views.py
- HeroScene.tsx
- safemode/index.ts
- make_user
- compilerOptions
- compilerOptions
- templates.py
- portal/tests.py
- staffing/tests.py
- Certificates.tsx
- students/models.py
- fees/admin.py
- SchoolClass
- outbox.py
- StaffUserViewSet
- list_backups
- components.json
- compilerOptions
- has_capability
- record
- whatsapp.py
- carousel.tsx
- pytest
- django_contrib
- test_setup_wizard.py
- parent_login.py
- core/models.py
- test_captcha.py
- register.py
- chart.tsx
- compilerOptions
- Blastup WhatsApp server (kalpintelligence/Blastup)
- VPS deployment guide (Ubuntu 24.04)
- rte/tests.py
- SchoolProfileSerializer
- report.py
- widget.js
- LKMS school management system
- UPI QR payment with staff verification
- Invoice and receipt numbering
- ParentCodeRequestSerializer
- test_after_promotion.py
- WhatsApp alerts
- Admission workflow (submitted to admitted)
- Enrollment
- students/tests.py
- Subject
- Board/school format checklist
- authentication.py
- TransferCertificateViewSet
- scripts
- ChangePasswordSerializer
- _FakeBlastup
- Setup wizard (deploy/setup_wizard.py)
- os
- manage.py
- OptOut
- StaffUserSerializer
- CalendarEntry
- django_apps
- push/tests.py
- AppSetup.tsx
- test_expenses.py
- messaging/views.py
- service.py
- school_upi_qr
- core/tests.py
- UdiseProfile
- SheetView
- OptOut
- whatsapp-report.service.ts
- captcha.py
- Lotus Kids School Fee UPI QR Code (example)
- fees/models.py
- staffing/serializers.py
- StaffMember
- update.sh
- Expenses.tsx
- lkms-backend
- select.tsx
- CLAUDE.md
- core/admin.py
- udise/services.py
- HomeworkViewSet
- expenses/views.py
- keys.py
- MeSerializer
- backup_status
- User
- navigation-menu.tsx
- GalleryViewSet
- LoginSerializer
- MemorySafeModeStore.ts
- IsParent
- records.py
- input-otp.tsx
- send_push.py
- School expense book: design
- Student records and certificates
- Late fees, fee reminders and parent messaging
- scroll-area.tsx
- Staff attendance, leave and substitutes
- admissions/apps.py
- assessments/apps.py
- attendance/apps.py
- certificates/apps.py
- core/apps.py
- exams/apps.py
- expenses/apps.py
- fees/apps.py
- homework/apps.py
- messaging/apps.py
- notices/apps.py
- portal/apps.py
- push/apps.py
- rte/apps.py
- schoolcalendar/apps.py
- staffing/apps.py
- students/apps.py
- udise/apps.py
- users/apps.py
- EXPENSES.md

## God Nodes (most connected - your core abstractions)
1. `cn()` - 254 edges
2. `Button` - 164 edges
3. `ErrorNote()` - 138 edges
4. `Input` - 118 edges
5. `react` - 106 edges
6. `record()` - 105 edges
7. `SchoolProfile` - 102 edges
8. `Panel()` - 102 edges
9. `Enrollment` - 86 edges
10. `Field()` - 83 edges

## Surprising Connections (you probably didn't know these)
- `Design` --references--> `PushMessage`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/push/models.py
- `Approaches` --references--> `Student`  [INFERRED]
  docs/superpowers/specs/2026-12-26-student-records-design.md → backend/students/models.py
- `Design` --references--> `notify()`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/core/notify.py
- `robots.txt disallow all` --conceptually_related_to--> `whatsapp service (Blastup server)`  [INFERRED]
  whatsapp-server/server/public/robots.txt → docker-compose.yml
- `Design` --references--> `PushSubscription`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/push/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **New school onboarding** — docs_new_school_answers_file, docs_new_school_setup_wizard, docs_new_school_setup_school_command, docs_student_import_bulk_import, docs_board_checks_board_format_checklist [EXTRACTED 1.00]
- **Scheduled server jobs (backup, fee reminders, WhatsApp sender)** — docs_backups_lkms_backup_timer, docs_deploy_lkms_fee_reminders_timer, docs_deploy_lkms_whatsapp_sender, docs_deploy_vps_deployment [EXTRACTED 1.00]
- **Invoice to UPI payment to staff-verified receipt** — docs_fees_invoice, docs_fees_pay_link, docs_fees_upi_qr_payment, docs_fees_send_fee_reminders, docs_whatsapp_whatsapp_alerts [EXTRACTED 1.00]

## Communities (218 total, 76 thin omitted)

### Community 0 - "lib/types.ts"
Cohesion: 0.04
Nodes (82): describeError(), onSignedOut(), readRefresh(), refreshAccess(), request(), RequestOptions, send(), tokens (+74 more)

### Community 1 - "whatsapp.service.ts"
Cohesion: 0.06
Nodes (43): @whiskeysockets/baileys, @whiskeysockets/baileys@^6.7.16, deleteSession(), getQR(), getStatus(), logout(), reconnect(), Chat (+35 more)

### Community 2 - "ExamTermViewSet"
Cohesion: 0.11
Nodes (10): ExamTermSerializer, Meta, GradeBandSerializer, Meta, RemarkRowSerializer, ResultRowSerializer, ResultSheetSerializer, SaveRemarksSerializer (+2 more)

### Community 3 - "cn"
Cohesion: 0.05
Nodes (73): navClass(), AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter(), AlertDialogHeader(), AlertDialogOverlay (+65 more)

### Community 4 - "command.tsx"
Cohesion: 0.11
Nodes (19): cmdk@^1.1.1, @radix-ui/react-dialog@^1.1.14, Command, CommandDialog(), CommandDialogProps, CommandEmpty, CommandGroup, CommandInput (+11 more)

### Community 5 - "SchoolProfile"
Cohesion: 0.09
Nodes (18): _id(), pdf(), GalleryPhoto, Meta, SchoolProfile, Meta, _base_url(), _class_range() (+10 more)

### Community 6 - "app.ts"
Cohesion: 0.08
Nodes (31): express, authenticate(), AuthRequest, requireAdmin(), loginLimiter, sendLimiter, validate(), ValidationTarget (+23 more)

### Community 7 - "AttendanceRecord"
Cohesion: 0.08
Nodes (19): AttendanceRecordAdmin, LeaveRequestAdmin, visible_to(), AttendanceRecord, Meta, Status, LeaveRequest, Meta (+11 more)

### Community 8 - "django_db"
Cohesion: 0.03
Nodes (47): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+39 more)

### Community 9 - "sidebar.tsx"
Cohesion: 0.05
Nodes (42): @radix-ui/react-separator@^1.1.7, @radix-ui/react-tooltip@^1.2.7, Separator, SheetContent, SheetContentProps, SheetDescription, SheetFooter(), SheetHeader() (+34 more)

### Community 10 - "admissions/views.py"
Cohesion: 0.04
Nodes (54): AdmissionApplicationAdmin, DocumentInline, DocumentTypeAdmin, HistoryInline, ApplicationDocument, Meta, Verification, ApplicationStatusChange (+46 more)

### Community 11 - "frontend/package.json"
Cohesion: 0.03
Nodes (83): dependencies, axios@^1.12.1, class-variance-authority@^0.7.1, date-fns@^3.6.0, fflate@^0.8.2, @hookform/resolvers@^3.10.0, next-themes@^0.3.0, @radix-ui/react-alert-dialog@^1.1.14 (+75 more)

### Community 12 - "setup_school.py"
Cohesion: 0.10
Nodes (23): Answers, ask(), ask_yes(), bell_times(), check_amount(), check_colour(), check_date(), check_list() (+15 more)

### Community 13 - "core/backup.py"
Cohesion: 0.15
Nodes (15): backup_dir(), BackupError, check(), create_backup(), _db(), _dump_database(), _last_migrations(), _pg_env() (+7 more)

### Community 14 - "AssessmentViewSet"
Cohesion: 0.07
Nodes (18): AssessmentAdmin, MarkInline, Assessment, Meta, Mark, Meta, AssessmentSerializer, Meta (+10 more)

### Community 15 - "utils.ts"
Cohesion: 0.06
Nodes (29): clsx@^2.1.1, @radix-ui/react-hover-card@^1.1.14, @radix-ui/react-popover@^1.1.14, @radix-ui/react-progress@^1.1.7, @radix-ui/react-slider@^1.3.5, @radix-ui/react-switch@^1.2.5, @radix-ui/react-toggle@^1.1.9, @radix-ui/react-toggle-group@^1.1.10 (+21 more)

### Community 16 - "admissions/tests.py"
Cohesion: 0.11
Nodes (29): AdmissionApplication, Meta, Status, apply(), approved_application(), test_aadhaar_is_masked_for_office_staff(), test_admit_checks_section_class_and_capacity(), test_admit_creates_student_guardians_and_enrollment() (+21 more)

### Community 17 - "Field"
Cohesion: 0.08
Nodes (47): CaptchaGate(), Challenge, ACCEPT, DocumentUploader(), Props, UploadedState, Field(), FieldProps (+39 more)

### Community 18 - "rte/views.py"
Cohesion: 0.06
Nodes (27): ReadOnly, RteClaim, Meta, RteRate, RteSeat, Meta, ClaimSerializer, Meta (+19 more)

### Community 19 - "whatsapp"
Cohesion: 0.05
Nodes (37): context, dockerfile, MONGODB_URI, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, REDIS_URL, interval (+29 more)

### Community 20 - "setup_wizard.py"
Cohesion: 0.09
Nodes (28): ask(), ask_settings(), ask_yes(), backend_values(), check_absolute(), check_db_name(), check_domain(), check_email() (+20 more)

### Community 21 - "chatbot.controller.ts"
Cohesion: 0.07
Nodes (32): handleWidgetMessage(), replyToLead(), updateChatbot(), testKnowledgeQuery(), ChatbotKnowledge, chatbotKnowledgeSchema, IChatbotKnowledge, ChatbotLead (+24 more)

### Community 22 - "env.ts"
Cohesion: 0.07
Nodes (43): dotenv, mongoose, dotenv@^16.6.1, createApp(), attemptConnection(), connectDatabase(), disconnectDatabase(), env (+35 more)

### Community 23 - "Button"
Cohesion: 0.05
Nodes (81): NativeSelect(), ErrorNote(), Panel(), TimetableGrid(), Button, useSessions(), useAuth(), formatTime() (+73 more)

### Community 24 - "users/views.py"
Cohesion: 0.21
Nodes (5): IssuedCodeSerializer, PermissionMatrixSerializer, TemporaryPasswordSerializer, TokenPairSerializer, LogoutSerializer

### Community 25 - "portal/views.py"
Cohesion: 0.11
Nodes (36): pdf_response(), ParentHomeworkSerializer, Meta, parent_homework(), AlertsPreferenceSerializer, ParentNoticeSerializer, Meta, parent_notices() (+28 more)

### Community 26 - "Invoice"
Cohesion: 0.11
Nodes (34): Invoice, Meta, Status, invoice(), class1(), current(), frontend_url(), generate() (+26 more)

### Community 27 - "Section"
Cohesion: 0.08
Nodes (27): AcademicSessionSerializer, Meta, PeriodSlotSerializer, Meta, SchoolClassSerializer, Meta, SectionSerializer, Meta (+19 more)

### Community 28 - "bulk_import.py"
Cohesion: 0.07
Nodes (31): _aadhaar(), attach_photos(), check(), fail(), take(), _choice(), _class_lookup(), Column (+23 more)

### Community 29 - "Input"
Cohesion: 0.09
Nodes (57): InvoiceBadge(), Input, Table, TableBody, TableCaption, TableCell, TableFooter, TableHead (+49 more)

### Community 30 - "AcademicSession"
Cohesion: 0.10
Nodes (17): AcademicSession, Meta, Section, Meta, TeachingAssignment, Meta, can_enter_marks(), test_copy_sections_keeps_existing_ones() (+9 more)

### Community 31 - "toast"
Cohesion: 0.06
Nodes (44): BroadcastPanel(), Audience, MessageParents(), Textarea, TextareaProps, Action, ActionType, actionTypes (+36 more)

### Community 32 - "ChildDetail.tsx"
Cohesion: 0.10
Nodes (23): CalendarList(), list(), dates(), HomeworkItem(), Badge(), BadgeProps, badgeVariants, CalendarEntry (+15 more)

### Community 33 - "whatsapp-builder.service.ts"
Cohesion: 0.14
Nodes (19): createCampaign(), Chatbot, chatbotRuleSchema, chatbotSchema, IChatbot, IChatbotFlowNode, IChatbotRule, createCampaign() (+11 more)

### Community 34 - "fees/views.py"
Cohesion: 0.05
Nodes (49): client_ip(), as_api_errors(), Installment, Meta, ApproveUpiSerializer, ConcessionSerializer, Meta, DecisionSerializer (+41 more)

### Community 35 - "certificates/services.py"
Cohesion: 0.10
Nodes (15): issue(), cancel(), DuesOutstanding, _enrollments_from_now(), fees_due(), issue(), last_enrollment(), snapshot() (+7 more)

### Community 36 - "leave.py"
Cohesion: 0.11
Nodes (17): can_take_attendance(), can_decide(), cancel(), decide(), enrollment_of(), request_leave(), students_on_leave(), can_edit() (+9 more)

### Community 37 - "undo"
Cohesion: 0.12
Nodes (11): check_sessions(), copy_sections(), overview(), pass_out_problem(), promote(), undo(), CopySectionsView, _PromotionBase (+3 more)

### Community 38 - "tables.py"
Cohesion: 0.15
Nodes (17): admissions(), attendance(), ColumnSerializer, fee_dues(), _label(), low_attendance(), _month(), _pct() (+9 more)

### Community 39 - "campaign.service.ts"
Cohesion: 0.06
Nodes (45): deleteCampaign(), getCampaign(), getCampaignLogs(), listCampaigns(), deleteMessage(), getChats(), getMessages(), listLeads() (+37 more)

### Community 41 - "labels.ts"
Cohesion: 0.08
Nodes (31): OneTimeSecret(), INVOICE_STYLE, STATUS_STYLE, VERIFICATION_ICON, VERIFICATION_STYLE, BLOOD_GROUPS, CATEGORIES, ENROLLMENT_STATUS_LABELS (+23 more)

### Community 42 - "server/package.json"
Cohesion: 0.02
Nodes (113): bcryptjs, compression, cookie-parser, cors, express-mongo-sanitize, express-rate-limit, express-validator, helmet (+105 more)

### Community 43 - "fees/services.py"
Cohesion: 0.09
Nodes (24): Concession, Kind, Meta, Status, Payment, Meta, Mode, Status (+16 more)

### Community 44 - "openai-assistant.service.ts"
Cohesion: 0.10
Nodes (28): AITrainingMessage, schema, IMessage, Message, messageSchema, MessageStatus, MessageType, basicReply() (+20 more)

### Community 46 - "OutgoingMessage"
Cohesion: 0.13
Nodes (26): OutgoingMessage, Kind, Meta, Status, expire_stale(), send_due(), sent_in_last_minute(), _alerts() (+18 more)

### Community 47 - "toast.tsx"
Cohesion: 0.23
Nodes (13): @radix-ui/react-toast@^1.2.14, Toast, ToastAction, ToastActionElement, ToastClose, ToastDescription, ToastProps, ToastTitle (+5 more)

### Community 48 - "form.tsx"
Cohesion: 0.13
Nodes (18): @radix-ui/react-label@^2.1.7, @radix-ui/react-slot@^1.2.3, react-hook-form@^7.61.1, FormControl, FormDescription, FormFieldContext, FormFieldContextValue, FormItem (+10 more)

### Community 50 - "auth.controller.ts"
Cohesion: 0.06
Nodes (35): jsonwebtoken, jsonwebtoken@^9.0.2, createApiKey(), deleteApiKey(), changePassword(), COOKIE_OPTIONS, getAICreditStatus(), login() (+27 more)

### Community 51 - "as_user"
Cohesion: 0.13
Nodes (25): create_test(), test_marks_above_maximum_are_refused(), test_subject_teacher_enters_and_publishes_marks(), test_teacher_cannot_create_tests_for_subjects_they_do_not_teach(), test_teachers_only_see_their_own_subjects(), payload(), school_day(), test_class_teacher_marks_and_corrects_attendance() (+17 more)

### Community 52 - "PeriodSlot"
Cohesion: 0.15
Nodes (9): PeriodSlot, Meta, TimetableEntry, Meta, Weekday, test_only_one_current_session(), test_teacher_sees_only_own_sections_and_timetable(), test_timetable_refuses_a_teacher_in_two_places_at_once() (+1 more)

### Community 53 - "lucide-react"
Cohesion: 0.07
Nodes (22): lucide-react@^0.462.0, @radix-ui/react-accordion@^1.2.11, @radix-ui/react-checkbox@^1.3.2, @radix-ui/react-radio-group@^1.3.7, react-day-picker@^8.10.1, react-resizable-panels@^2.1.9, AccordionContent, AccordionItem (+14 more)

### Community 54 - "reminder.service.ts"
Cohesion: 0.15
Nodes (27): cancel(), update(), Contact, IContact, cancelTask(), createReminderFromMessage(), createSendMessage(), deliveryJid() (+19 more)

### Community 55 - "Student"
Cohesion: 0.14
Nodes (24): Student, Meta, Status, admin(), jpeg(), photo_zip(), row(), sheet() (+16 more)

### Community 56 - "StaffMember"
Cohesion: 0.10
Nodes (11): parse_month(), is_working_day(), DateQuerySerializer, LeaveTypeViewSet, LeaveViewSet, MonthView, MyCoversView, query_date() (+3 more)

### Community 58 - "staffing/services.py"
Cohesion: 0.15
Nodes (19): LeaveRequest, Meta, Status, apply_for_leave(), approved_leave(), assign(), away_on(), balances() (+11 more)

### Community 59 - "message.service.ts"
Cohesion: 0.08
Nodes (43): @hapi/boom, @hapi/boom@^10.0.1, reCampaign(), getChat(), markRead(), fileFilter(), sendAudio(), sendButton() (+35 more)

### Community 60 - "App.tsx"
Cohesion: 0.06
Nodes (50): App(), queryClient, PhotoReel(), ReelButton(), navClass(), PublicLayout(), SchoolName(), StaffHome() (+42 more)

### Community 61 - "exams/views.py"
Cohesion: 0.10
Nodes (18): CopySectionsSerializer, _Pair, PromoteSerializer, PromotionRowSerializer, PromotionStudentSerializer, TargetSectionSerializer, UndoPromotionSerializer, sees_all() (+10 more)

### Community 62 - "HeroScene.tsx"
Cohesion: 0.14
Nodes (19): canRun3D(), Hero3D(), HeroFallback(), cube(), HeroScene, blockFace(), build(), block() (+11 more)

### Community 63 - "safemode/index.ts"
Cohesion: 0.23
Nodes (14): safeModeErrorHandler(), SafeModeError, SafeModeErrorCode, computeNextTier(), getTierConfig(), LINK_REGEX, SENDING_WINDOW_END_UTC, SENDING_WINDOW_START_UTC (+6 more)

### Community 64 - "make_user"
Cohesion: 0.22
Nodes (9): _client(), make_user(), test_login_returns_tokens_and_capabilities(), test_logout_blacklists_refresh_token(), test_principal_cannot_create_or_reset_administrators(), test_reset_password_forces_a_change(), test_staff_cannot_deactivate_themselves(), test_temporary_password_only_allows_changing_it() (+1 more)

### Community 65 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, baseUrl, isolatedModules, jsx, lib, module, moduleDetection (+12 more)

### Community 66 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, declaration, declarationMap, emitDecoratorMetadata, esModuleInterop, experimentalDecorators, forceConsistentCasingInFileNames, lib (+12 more)

### Community 67 - "templates.py"
Cohesion: 0.16
Nodes (21): _about(), admission_status_changed(), admission_submitted(), attendance_absent(), custom_message(), _date(), fee_payment_received(), fee_reminder() (+13 more)

### Community 68 - "portal/tests.py"
Cohesion: 0.13
Nodes (15): attempts(), test_audit_address_is_the_one_our_proxy_saw(), test_changing_the_forwarded_header_does_not_reset_the_login_limit(), test_different_visitors_have_their_own_limit(), test_limit_counts_are_kept_in_the_database(), code_from_log(), sign_in(), test_code_works_once_and_expires() (+7 more)

### Community 69 - "staffing/tests.py"
Cohesion: 0.12
Nodes (29): StaffAttendance, Meta, Status, Substitution, Meta, apply(), casual(), member() (+21 more)

### Community 70 - "Certificates.tsx"
Cohesion: 0.12
Nodes (29): TabsContent, TabsList, TabsTrigger, fetchFileUrl(), TC_STATUS_LABELS, TransferCertificate, SignIn(), Certificates() (+21 more)

### Community 71 - "students/models.py"
Cohesion: 0.08
Nodes (19): Migration, get_private_storage(), RandomPath, GuardianAdmin, StudentAdmin, StudentGuardianInline, template_workbook(), Category (+11 more)

### Community 72 - "fees/admin.py"
Cohesion: 0.09
Nodes (19): ConcessionAdmin, FeeAmountInline, FeeHeadAdmin, InstallmentAdmin, InvoiceAdmin, LineInline, PaymentAdmin, PaymentInline (+11 more)

### Community 73 - "SchoolClass"
Cohesion: 0.13
Nodes (11): SchoolClass, Meta, Person, run(), test_accept_defaults_stops_at_a_missing_answer(), test_green_valley_from_its_answers_file_without_questions(), test_lotus_kids_interactively(), test_replaces_placeholder_classes_and_fees() (+3 more)

### Community 74 - "outbox.py"
Cohesion: 0.14
Nodes (6): Command, _failed(), _redact(), retry(), send_one(), _sent_today()

### Community 76 - "list_backups"
Cohesion: 0.12
Nodes (7): copy_offsite(), list_backups(), prune(), _stamp(), to_keep(), Command, test_retention_keeps_daily_weekly_and_monthly()

### Community 77 - "components.json"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 78 - "compilerOptions"
Cohesion: 0.12
Nodes (15): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+7 more)

### Community 79 - "has_capability"
Cohesion: 0.05
Nodes (23): EnrollmentSerializer, Meta, has_permission(), has_capability(), roles_for(), NoticeAdmin, Notice, Audience (+15 more)

### Community 80 - "record"
Cohesion: 0.10
Nodes (6): record(), GradeBandViewSet, waive(), ClaimViewSet, CalendarViewSet, date_param()

### Community 81 - "whatsapp.py"
Cohesion: 0.17
Nodes (7): test_http_client_talks_to_the_blastup_api(), _call(), qr_code(), reconnect(), send_text(), status(), WhatsAppError

### Community 82 - "carousel.tsx"
Cohesion: 0.15
Nodes (15): embla-carousel-react@^8.6.0, Carousel, CarouselApi, CarouselContent, CarouselContext, CarouselContextProps, CarouselItem, CarouselNext (+7 more)

### Community 83 - "pytest"
Cohesion: 0.36
Nodes (6): test_backup_command_and_check_only_restore(), test_backup_contains_manifest_database_and_files(), test_damaged_backup_is_refused(), test_offsite_copy_command(), test_unsafe_paths_are_refused(), where()

### Community 84 - "django_contrib"
Cohesion: 0.15
Nodes (10): AcademicSessionAdmin, EnrollmentAdmin, SchoolClassAdmin, SectionAdmin, TeachingAssignmentAdmin, TimetableEntryAdmin, HomeworkAdmin, Homework (+2 more)

### Community 85 - "test_setup_wizard.py"
Cohesion: 0.19
Nodes (8): answer(), repo(), test_dry_run_as_root_only_shows_commands(), test_first_run_writes_settings(), test_not_saving_changes_nothing(), test_running_again_keeps_secrets_and_other_settings(), test_school_answers_file_suggests_the_answers(), wizard()

### Community 86 - "parent_login.py"
Cohesion: 0.15
Nodes (12): Guardian, Meta, LoginCode, Meta, Source, has_children(), _hash(), issue_code() (+4 more)

### Community 87 - "core/models.py"
Cohesion: 0.09
Nodes (20): _d(), pdf(), _card(), id_cards_pdf(), _photo(), _wrap(), _d(), tc_pdf() (+12 more)

### Community 88 - "test_captcha.py"
Cohesion: 0.18
Nodes (4): readable(), solve(), test_application_needs_a_pass_used_once(), test_switching_it_off()

### Community 89 - "register.py"
Cohesion: 0.15
Nodes (13): TransferCertificate, Meta, Status, _date(), _natural(), rows(), request_tc(), test_date_of_birth_in_words() (+5 more)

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

### Community 94 - "rte/tests.py"
Cohesion: 0.17
Nodes (8): FeeHead, Meta, fees(), open_seat(), test_claims_are_capped_at_the_lower_of_state_amount_and_class_fee(), test_ending_a_seat_brings_fees_back_and_it_can_be_reopened(), test_free_seat_ends_after_class_8(), test_seat_marks_the_child_and_no_invoice_is_raised()

### Community 95 - "SchoolProfileSerializer"
Cohesion: 0.21
Nodes (3): SchoolProfileSerializer, Meta, SchoolProfileView

### Community 96 - "report.py"
Cohesion: 0.13
Nodes (14): _results(), bands(), grade_for(), percent(), ReportCardEntry, Meta, build(), enrollment_for() (+6 more)

### Community 97 - "widget.js"
Cohesion: 0.24
Nodes (3): addMessage(), buildLeadForm(), setOpen()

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
Cohesion: 0.27
Nodes (4): ParentCodeRequestSerializer, IssueParentCodeView, LogoutView, ParentCodeRequestView

### Community 103 - "test_after_promotion.py"
Cohesion: 0.21
Nodes (18): promote_both(), test_leave_can_still_be_asked_and_decided(), test_messages_still_reach_promoted_and_detained_children(), test_records_can_still_be_printed(), test_register_shows_the_class_being_attended_not_the_next_one(), year(), ask(), school_day() (+10 more)

### Community 104 - "WhatsApp alerts"
Cohesion: 0.29
Nodes (7): JWT Authentication, School-wide CSV reports, Daily attendance register, Notices, Teacher portal (My classes), Timetable and bell times, WhatsApp alerts

### Community 105 - "Admission workflow (submitted to admitted)"
Cohesion: 0.32
Nodes (6): Admission (S.R.) number, Admission workflow (submitted to admitted), Audit log, Public admissions API (apply/track/documents), Bulk student import (import_students), Sample .xlsx template

### Community 106 - "Enrollment"
Cohesion: 0.15
Nodes (18): Enrollment, Meta, Status, final_class(), send(), test_a_student_cannot_be_moved_twice(), test_capacity_is_respected(), test_nothing_is_saved_when_one_row_is_wrong() (+10 more)

### Community 108 - "Subject"
Cohesion: 0.13
Nodes (7): Subject, Meta, Command, current_session_dates(), seed_reference_data(), Migration, timetable()

### Community 109 - "Board/school format checklist"
Cohesion: 0.38
Nodes (7): Board/school format checklist, Co-scholastic areas (CO_SCHOLASTIC_AREAS), Grade scale placeholder, RBSE / Shala Darpan (Rajasthan board), Exam term, Report card, Tests and marks

### Community 111 - "TransferCertificateViewSet"
Cohesion: 0.17
Nodes (4): IssueSerializer, TransferCertificateSerializer, Meta, TransferCertificateViewSet

### Community 112 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, build:dev, dev, lint, preview, typecheck

### Community 115 - "Setup wizard (deploy/setup_wizard.py)"
Cohesion: 0.70
Nodes (5): Answers file (school.json), manage.py setup_school, Setup wizard (deploy/setup_wizard.py), Green Valley sample CBSE school answers, Lotus Kids School answers

### Community 116 - "os"
Cohesion: 0.12
Nodes (7): env_bool(), env_list(), chown(), create_folders(), install(), save_env(), stage_answers()

### Community 118 - "OptOut"
Cohesion: 0.13
Nodes (8): due_messages(), test_broadcasts_wait_behind_other_alerts(), test_nothing_is_sent_while_whatsapp_is_off(), test_one_student_message_is_personalised(), test_placeholders_replace_the_greeting(), test_preview_counts_without_sending(), test_whole_school_sends_one_message_per_child(), wa()

### Community 119 - "StaffUserSerializer"
Cohesion: 0.25
Nodes (3): _mobile(), StaffUserSerializer, Meta

### Community 120 - "CalendarEntry"
Cohesion: 0.14
Nodes (8): CalendarEntryAdmin, CalendarEntry, Kind, Meta, CalendarEntrySerializer, Meta, test_attendance_cannot_be_marked_on_a_holiday(), test_students_only_holiday_is_a_working_day_for_staff()

### Community 122 - "push/tests.py"
Cohesion: 0.13
Nodes (18): PushMessage, Status, _contact(), send_due(), absent(), device(), parent(), sent() (+10 more)

### Community 123 - "AppSetup.tsx"
Cohesion: 0.20
Nodes (19): AppSetup(), KEY, AuthProvider(), current(), disablePush(), enablePush(), keyBytes(), pushSupported() (+11 more)

### Community 124 - "test_expenses.py"
Cohesion: 0.12
Nodes (22): AuditLog, Meta, accountant(), add(), category(), data(), pay(), principal() (+14 more)

### Community 125 - "messaging/views.py"
Cohesion: 0.11
Nodes (15): summary(), OptOutSerializer, Meta, OutgoingMessageSerializer, Meta, QrSerializer, SendMessageSerializer, SendResultSerializer (+7 more)

### Community 126 - "service.py"
Cohesion: 0.07
Nodes (16): in_quiet_hours(), PushSubscription, Meta, _message(), _page(), queue(), welcome(), EndpointSerializer (+8 more)

### Community 127 - "school_upi_qr"
Cohesion: 0.19
Nodes (7): PublicSchoolSerializer, Meta, health(), _picture_response(), public_school(), school_logo(), school_upi_qr()

### Community 128 - "core/tests.py"
Cohesion: 0.16
Nodes (12): test_admission_register_lists_everyone_in_number_order(), test_bonafide_is_numbered_frozen_and_cancelled_by_the_principal(), test_id_cards_print_with_and_without_photos(), png_file(), test_admin_sets_logo_qr_and_colour(), test_gallery_admin_adds_photos_everyone_sees_them(), test_health_and_public_school(), test_map_and_social_links_are_public() (+4 more)

### Community 129 - "UdiseProfile"
Cohesion: 0.14
Nodes (11): UdiseProfile, Meta, ConsentSerializer, Meta, ProfileSerializer, Meta, ConsentFormView, ConsentView (+3 more)

### Community 130 - "SheetView"
Cohesion: 0.23
Nodes (7): AttendanceMarkSerializer, MonthSummaryRowSerializer, SheetQuerySerializer, SheetSerializer, MonthSummaryView, SheetView, visible_section()

### Community 131 - "OptOut"
Cohesion: 0.17
Nodes (7): OptOutAdmin, OutgoingMessageAdmin, OptOut, Meta, recipients(), send(), test_parent_can_turn_alerts_off_and_on()

### Community 132 - "whatsapp-report.service.ts"
Cohesion: 0.18
Nodes (15): DeliveryStatus, historyEntrySchema, IReminder, Reminder, ReminderActionType, reminderSchema, ReminderStatus, campaignReport() (+7 more)

### Community 133 - "captcha.py"
Cohesion: 0.13
Nodes (8): _answer_hash(), enabled(), new_challenge(), _picture(), _use_once(), verify_answer(), UsedCaptcha, CaptchaView

### Community 134 - "Lotus Kids School Fee UPI QR Code (example)"
Cohesion: 1.00
Nodes (3): Lotus Kids School Fee UPI QR Code (example), Lotus Kids Education Society (UPI merchant), UPI Scan & Pay Fee Payment

### Community 135 - "fees/models.py"
Cohesion: 0.08
Nodes (22): apply_late_fees(), fee_for(), band(), Command, Command, UpiSubmission, Meta, Status (+14 more)

### Community 136 - "staffing/serializers.py"
Cohesion: 0.12
Nodes (13): LeaveType, Meta, ApplySerializer, AssignSerializer, DecideSerializer, LeaveSerializer, Meta, LeaveTypeSerializer (+5 more)

### Community 139 - "Expenses.tsx"
Cohesion: 0.25
Nodes (8): Expense, ExpenseSummary, ExpenseForm(), empty(), downloadCsv(), Expenses(), Summary(), Totals()

### Community 165 - "select.tsx"
Cohesion: 0.24
Nodes (9): @radix-ui/react-select@^2.2.5, SelectContent, SelectItem, SelectLabel, SelectScrollDownButton, SelectScrollUpButton, SelectSeparator, SelectTrigger (+1 more)

### Community 168 - "udise/services.py"
Cohesion: 0.10
Nodes (21): ApaarConsentAdmin, UdiseProfileAdmin, ApaarConsent, Decision, Meta, Proof, Distance, Education (+13 more)

### Community 170 - "expenses/views.py"
Cohesion: 0.05
Nodes (22): GalleryPhotoSerializer, Meta, detect_type(), private_file_response(), validate_upload(), Expense, Meta, Mode (+14 more)

### Community 171 - "keys.py"
Cohesion: 0.15
Nodes (8): _b64(), _derive(), private_key(), public_key(), deliver(), send_one(), test_public_key_is_stable_and_follows_the_secret(), test_real_encryption_accepts_our_key()

### Community 172 - "MeSerializer"
Cohesion: 0.25
Nodes (6): MeSerializer, Meta, ParentCodeVerifySerializer, MeView, ParentCodeVerifyView, tokens_for()

### Community 173 - "backup_status"
Cohesion: 0.25
Nodes (4): status(), backup_status(), BackupStatusSerializer, _backups()

### Community 174 - "User"
Cohesion: 0.18
Nodes (3): UserAdmin, User, Role

### Community 175 - "navigation-menu.tsx"
Cohesion: 0.24
Nodes (9): @radix-ui/react-navigation-menu@^1.2.13, NavigationMenu, NavigationMenuContent, NavigationMenuIndicator, NavigationMenuList, NavigationMenuTrigger, navigationMenuTriggerStyle, NavigationMenuViewport (+1 more)

### Community 178 - "MemorySafeModeStore.ts"
Cohesion: 0.67
Nodes (3): defaultState(), PhoneState, todayUtc()

### Community 181 - "records.py"
Cohesion: 0.06
Nodes (14): BonafideCertificateAdmin, TransferCertificateAdmin, BonafideCertificate, Meta, BonafideViewSet, IdCardsView, RegisterView, BonafideSerializer (+6 more)

### Community 184 - "input-otp.tsx"
Cohesion: 0.29
Nodes (6): input-otp@^1.4.2, InputOTP, InputOTPGroup, InputOTPSeparator, InputOTPSlot, input-otp

### Community 189 - "School expense book: design"
Cohesion: 0.33
Nodes (5): Approaches, Intent, Not included, Rules, School expense book: design

### Community 193 - "Student records and certificates"
Cohesion: 0.40
Nodes (4): Certificates and register, RTE seats, Student records and certificates, UDISE+ and APAAR

### Community 195 - "Late fees, fee reminders and parent messaging"
Cohesion: 0.40
Nodes (4): Approaches, Decisions, Intent, Late fees, fee reminders and parent messaging

### Community 196 - "scroll-area.tsx"
Cohesion: 0.50
Nodes (4): @radix-ui/react-scroll-area@^1.2.9, ScrollArea, ScrollBar, @radix-ui/react-scroll-area

### Community 198 - "Staff attendance, leave and substitutes"
Cohesion: 0.50
Nodes (3): Choices made, Rules, Staff attendance, leave and substitutes

## Knowledge Gaps
- **16 isolated node(s):** `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data`, `TC number format`, `Concession` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1437 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **76 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `Field` to `lib/types.ts`, `cn`, `command.tsx`, `sidebar.tsx`, `frontend/package.json`, `utils.ts`, `Button`, `Input`, `toast`, `ChildDetail.tsx`, `labels.ts`, `toast.tsx`, `form.tsx`, `lucide-react`, `App.tsx`, `HeroScene.tsx`, `Certificates.tsx`, `carousel.tsx`, `chart.tsx`, `AppSetup.tsx`, `Expenses.tsx`, `select.tsx`, `navigation-menu.tsx`, `input-otp.tsx`, `scroll-area.tsx`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **What connects `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `lib/types.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.037227722772277226 - nodes in this community are weakly interconnected._
- **Should `whatsapp.service.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.06033182503770739 - nodes in this community are weakly interconnected._
- **Should `ExamTermViewSet` be split into smaller, more focused modules?**
  _Cohesion score 0.11375661375661375 - nodes in this community are weakly interconnected._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.0455480458419042 - nodes in this community are weakly interconnected._
- **Should `command.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11255411255411256 - nodes in this community are weakly interconnected._