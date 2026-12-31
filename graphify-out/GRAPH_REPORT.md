# Graph Report - LKMS  (2026-12-31)

## Corpus Check
- 601 files · ~211,797 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 5, .service 5, .example 3)

## Summary
- 4896 nodes · 14312 edges · 236 communities (153 shown, 83 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 1081 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `eb50fd98`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- toast
- whatsapp.service.ts
- todayISO
- cn
- command.tsx
- school_upi_qr
- app.ts
- ApplicationViewSet
- django_db
- sidebar.tsx
- DocumentType
- frontend/package.json
- Command
- core/backup.py
- Mark
- utils.ts
- admissions/tests.py
- Button
- rte/views.py
- whatsapp
- setup_wizard.py
- chatbot.controller.ts
- env.ts
- Setup.tsx
- users/views.py
- portal/views.py
- Invoice
- academics/views.py
- bulk_import.py
- formatDate
- upi.py
- lib/types.ts
- dependencies
- Expenses.tsx
- fees/views.py
- Enrollment
- staffing/services.py
- Student
- report_table
- campaign.service.ts
- ISafeModeStore
- labels.ts
- devDependencies
- fees/services.py
- Message.ts
- PrivateStorage
- OutgoingMessage
- toast.tsx
- form.tsx
- RedisSafeModeStore
- auth.controller.ts
- as_user
- .constructor
- pagination.tsx
- reminder.service.ts
- io
- StaffMember
- MemorySafeModeStore
- test_promotion.py
- message.service.ts
- App.tsx
- academics/models.py
- HeroScene.tsx
- safemode/index.ts
- make_user
- compilerOptions
- compilerOptions
- templates.py
- test_rate_limits.py
- staffing/tests.py
- Panel
- test_diary.py
- fees/admin.py
- tables.py
- outbox.py
- server/package.json
- RandomPath
- components.json
- compilerOptions
- Notice
- ask
- whatsapp.py
- carousel.tsx
- attach_photos
- parent.py
- test_setup_wizard.py
- Guardian
- SchoolProfile
- test_captcha.py
- as_api_errors
- chart.tsx
- compilerOptions
- Blastup WhatsApp server (kalpintelligence/Blastup)
- VPS deployment guide (Ubuntu 24.04)
- SchoolClass
- SchoolProfileSerializer
- json
- widget.js
- setup_school.py
- LKMS school management system
- UPI QR payment with staff verification
- Invoice and receipt numbering
- whatsapp-report.service.ts
- test_after_promotion.py
- WhatsApp alerts
- Admission workflow (submitted to admitted)
- conftest.py
- students/tests.py
- admissions/admin.py
- Board/school format checklist
- authentication.py
- certificates/tests.py
- scripts
- Expense
- _FakeBlastup
- Setup wizard (deploy/setup_wizard.py)
- os
- ApplicationDocument
- PublicDocumentSerializer
- class-variance-authority
- attendance/tests.py
- django_apps
- push/tests.py
- AppSetup.tsx
- test_expenses.py
- OutgoingMessageSerializer
- service.py
- PeriodSlot
- 0002_starter_categories.py
- AdmissionApplication
- keys.py
- drawer.tsx
- campaign.service.ts
- captcha.py
- Lotus Kids School Fee UPI QR Code (example)
- core/models.py
- check
- template_workbook
- update.sh
- portal/tests.py
- lkms-backend
- ParentHomeworkSerializer
- CLAUDE.md
- AuditLog
- export
- record
- ExpenseSerializer
- restore_backup.py
- Homework diary for parents
- list_backups
- security.ts
- run
- ReadOnly
- Student records and certificates: design
- migrate-safemode.ts
- IsParent
- ApplicationFormSerializer
- Concessions.tsx
- PageSizePagination
- academics/admin.py
- Subject
- scripts
- notifications.py
- .periods
- SummaryView
- School expense book: design
- scroll-area.tsx
- .documents
- Report
- Student records and certificates
- 0002_default_leave_types.py
- Late fees, fee reminders and parent messaging
- compression
- dotenv
- Staff attendance, leave and substitutes
- admissions/apps.py
- assessments/apps.py
- attendance/apps.py
- certificates/apps.py
- core/apps.py
- exams/apps.py
- expenses/apps.py
- multer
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
- pino-pretty
- prettier
- sharp
- socket.io
- @whiskeysockets/baileys
- @types/node@^22.0.0

## God Nodes (most connected - your core abstractions)
1. `cn()` - 256 edges
2. `Button` - 171 edges
3. `ErrorNote()` - 144 edges
4. `Input` - 125 edges
5. `record()` - 109 edges
6. `react` - 109 edges
7. `SchoolProfile` - 108 edges
8. `Panel()` - 104 edges
9. `Enrollment` - 86 edges
10. `Field()` - 83 edges

## Surprising Connections (you probably didn't know these)
- `Approaches` --references--> `Student`  [INFERRED]
  docs/superpowers/specs/2026-12-26-student-records-design.md → backend/students/models.py
- `Design` --references--> `queue()`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/push/service.py
- `Design` --references--> `notify()`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/core/notify.py
- `robots.txt disallow all` --conceptually_related_to--> `whatsapp service (Blastup server)`  [INFERRED]
  whatsapp-server/server/public/robots.txt → docker-compose.yml
- `Design` --references--> `PushMessage`  [INFERRED]
  docs/superpowers/specs/2026-12-26-parent-app-push-design.md → backend/push/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **New school onboarding** — docs_new_school_answers_file, docs_new_school_setup_wizard, docs_new_school_setup_school_command, docs_student_import_bulk_import, docs_board_checks_board_format_checklist [EXTRACTED 1.00]
- **Scheduled server jobs (backup, fee reminders, WhatsApp sender)** — docs_backups_lkms_backup_timer, docs_deploy_lkms_fee_reminders_timer, docs_deploy_lkms_whatsapp_sender, docs_deploy_vps_deployment [EXTRACTED 1.00]
- **Invoice to UPI payment to staff-verified receipt** — docs_fees_invoice, docs_fees_pay_link, docs_fees_upi_qr_payment, docs_fees_send_fee_reminders, docs_whatsapp_whatsapp_alerts [EXTRACTED 1.00]

## Communities (236 total, 83 thin omitted)

### Community 0 - "toast"
Cohesion: 0.06
Nodes (27): addToRemoveQueue(), dispatch(), reducer(), toast(), dismiss(), update(), shrinkImage(), AttendanceMonthRow (+19 more)

### Community 1 - "whatsapp.service.ts"
Cohesion: 0.07
Nodes (38): getQR(), getStatus(), logout(), reconnect(), Chat, InstanceStatus, IWhatsAppInstance, WhatsAppInstance (+30 more)

### Community 2 - "todayISO"
Cohesion: 0.13
Nodes (26): todayISO(), Balance, Board, CoverRow, Leave, LeaveType, Member, MonthRow (+18 more)

### Community 3 - "cn"
Cohesion: 0.04
Nodes (75): lucide-react@^0.462.0, navClass(), navClass(), AccordionContent, AccordionItem, AccordionTrigger, Breadcrumb, BreadcrumbEllipsis() (+67 more)

### Community 4 - "command.tsx"
Cohesion: 0.11
Nodes (19): cmdk@^1.1.1, @radix-ui/react-dialog@^1.1.14, Command, CommandDialog(), CommandDialogProps, CommandEmpty, CommandGroup, CommandInput (+11 more)

### Community 5 - "school_upi_qr"
Cohesion: 0.13
Nodes (9): enabled(), PublicSchoolSerializer, Meta, CaptchaView, health(), _picture_response(), public_school(), school_logo() (+1 more)

### Community 6 - "app.ts"
Cohesion: 0.08
Nodes (36): express, createApp(), authenticate(), AuthRequest, requireAdmin(), ApiError, errorHandler(), notFoundHandler() (+28 more)

### Community 7 - "ApplicationViewSet"
Cohesion: 0.19
Nodes (5): ApplicationDetailSerializer, Meta, ApproveSerializer, TransitionSerializer, ApplicationViewSet

### Community 8 - "django_db"
Cohesion: 0.03
Nodes (54): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+46 more)

### Community 9 - "sidebar.tsx"
Cohesion: 0.05
Nodes (42): @radix-ui/react-separator@^1.1.7, @radix-ui/react-tooltip@^1.2.7, Separator, SheetContent, SheetContentProps, SheetDescription, SheetFooter(), SheetHeader() (+34 more)

### Community 10 - "DocumentType"
Cohesion: 0.21
Nodes (6): DocumentType, Meta, DocumentTypeSerializer, Meta, DocumentTypeViewSet, PublicDocumentTypesView

### Community 11 - "frontend/package.json"
Cohesion: 0.03
Nodes (88): dependencies, axios@^1.12.1, date-fns@^3.6.0, fflate@^0.8.2, @hookform/resolvers@^3.10.0, input-otp@^1.4.2, next-themes@^0.3.0, @radix-ui/react-accordion@^1.2.11 (+80 more)

### Community 12 - "Command"
Cohesion: 0.13
Nodes (5): Answers, check_colour(), Command, detect_type(), validate_upload()

### Community 13 - "core/backup.py"
Cohesion: 0.13
Nodes (20): backup_dir(), BackupError, check(), copy_offsite(), create_backup(), _db(), _dump_database(), _last_migrations() (+12 more)

### Community 14 - "Mark"
Cohesion: 0.09
Nodes (15): test_overview_shows_the_last_exam_result(), AssessmentAdmin, MarkInline, Assessment, Meta, Mark, Meta, AssessmentSerializer (+7 more)

### Community 15 - "utils.ts"
Cohesion: 0.06
Nodes (27): clsx@^2.1.1, @radix-ui/react-avatar@^1.1.10, @radix-ui/react-checkbox@^1.3.2, @radix-ui/react-hover-card@^1.1.14, @radix-ui/react-popover@^1.1.14, @radix-ui/react-progress@^1.1.7, @radix-ui/react-slider@^1.3.5, @radix-ui/react-switch@^1.2.5 (+19 more)

### Community 16 - "admissions/tests.py"
Cohesion: 0.16
Nodes (25): apply(), approved_application(), test_aadhaar_is_masked_for_office_staff(), test_admit_checks_section_class_and_capacity(), test_admit_creates_student_guardians_and_enrollment(), test_application_numbers_are_sequential(), test_approval_waits_for_verified_documents(), test_decided_application_cannot_be_edited_or_receive_documents() (+17 more)

### Community 17 - "Button"
Cohesion: 0.06
Nodes (67): CaptchaGate(), Challenge, DocumentUploader(), Field(), StatusBadge(), VerificationBadge(), Alert, AlertDescription (+59 more)

### Community 18 - "rte/views.py"
Cohesion: 0.06
Nodes (27): RteClaim, Meta, RteRate, RteSeat, Meta, ClaimSerializer, Meta, EndSeatSerializer (+19 more)

### Community 19 - "whatsapp"
Cohesion: 0.05
Nodes (37): context, dockerfile, MONGODB_URI, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, REDIS_URL, interval (+29 more)

### Community 20 - "setup_wizard.py"
Cohesion: 0.08
Nodes (32): ask(), ask_settings(), ask_yes(), backend_values(), check_absolute(), check_db_name(), check_domain(), check_email() (+24 more)

### Community 21 - "chatbot.controller.ts"
Cohesion: 0.07
Nodes (32): handleWidgetMessage(), replyToLead(), updateChatbot(), testKnowledgeQuery(), ChatbotKnowledge, chatbotKnowledgeSchema, IChatbotKnowledge, ChatbotLead (+24 more)

### Community 22 - "env.ts"
Cohesion: 0.08
Nodes (35): jsonwebtoken, mongoose, jsonwebtoken@^9.0.2, attemptConnection(), connectDatabase(), disconnectDatabase(), env, Env (+27 more)

### Community 23 - "Setup.tsx"
Cohesion: 0.06
Nodes (60): BroadcastPanel(), NativeSelect(), MessageParents(), ErrorNote(), TabsContent, TabsList, TabsTrigger, ALL (+52 more)

### Community 24 - "users/views.py"
Cohesion: 0.04
Nodes (31): children_for_phone(), has_children(), _hash(), issue_code(), _new_code(), request_code(), verify(), ChangePasswordSerializer (+23 more)

### Community 25 - "portal/views.py"
Cohesion: 0.05
Nodes (62): AttendanceRecordAdmin, LeaveRequestAdmin, cancel(), decide(), enrollment_of(), request_leave(), AttendanceRecord, Meta (+54 more)

### Community 26 - "Invoice"
Cohesion: 0.13
Nodes (29): Invoice, Meta, Status, invoice(), generate(), invoice(), make_student(), pay_url() (+21 more)

### Community 27 - "academics/views.py"
Cohesion: 0.07
Nodes (34): TeachingAssignment, Meta, TimetableEntry, Meta, Weekday, AcademicSessionSerializer, Meta, EnrollmentSerializer (+26 more)

### Community 28 - "bulk_import.py"
Cohesion: 0.19
Nodes (9): _aadhaar(), _class_lookup(), Column, _digits(), _norm_header(), _pincode(), _read_csv(), read_sheet() (+1 more)

### Community 29 - "formatDate"
Cohesion: 0.09
Nodes (59): App(), queryClient, StaffHome(), InvoiceBadge(), Table, TableBody, TableCell, TableFooter (+51 more)

### Community 30 - "upi.py"
Cohesion: 0.12
Nodes (16): Payment, Meta, Mode, Status, UpiSubmission, Meta, Status, PublicInvoiceSerializer (+8 more)

### Community 31 - "lib/types.ts"
Cohesion: 0.05
Nodes (105): CalendarList(), list(), dates(), FieldProps, HomeworkItem(), Props, Audience, Badge() (+97 more)

### Community 32 - "dependencies"
Cohesion: 0.06
Nodes (31): bcryptjs, cookie-parser, express-rate-limit, express-validator, ioredis, pino, qrcode, swagger-jsdoc (+23 more)

### Community 33 - "Expenses.tsx"
Cohesion: 0.14
Nodes (19): formatMoney(), Expense, ExpenseSummary, PayPage, PublicInvoice, base(), History(), InvoiceTable() (+11 more)

### Community 34 - "fees/views.py"
Cohesion: 0.05
Nodes (43): Installment, Meta, ApproveUpiSerializer, ConcessionSerializer, Meta, DecisionSerializer, FeeAmountBulkSerializer, FeeAmountSerializer (+35 more)

### Community 35 - "Enrollment"
Cohesion: 0.03
Nodes (40): AcademicSession, Meta, Enrollment, Meta, Status, BonafideCertificateAdmin, TransferCertificateAdmin, issue() (+32 more)

### Community 36 - "staffing/services.py"
Cohesion: 0.05
Nodes (38): CalendarEntryAdmin, CalendarEntry, Kind, Meta, CalendarEntrySerializer, Meta, holiday_on(), holidays_between() (+30 more)

### Community 37 - "Student"
Cohesion: 0.11
Nodes (12): check_sessions(), copy_sections(), overview(), pass_out_problem(), promote(), undo(), recipients(), Student (+4 more)

### Community 38 - "report_table"
Cohesion: 0.47
Nodes (3): _plain(), report_list(), report_table()

### Community 39 - "campaign.service.ts"
Cohesion: 0.07
Nodes (39): deleteMessage(), getChat(), getChats(), getMessages(), markRead(), listLeads(), deleteContact(), getContact() (+31 more)

### Community 40 - "ISafeModeStore"
Cohesion: 0.13
Nodes (5): createSafeModeRouter(), SafeModeManager, ISafeModeStore, wrapBaileysSocket(), main()

### Community 41 - "labels.ts"
Cohesion: 0.07
Nodes (31): ACCEPT, Props, UploadedState, OneTimeSecret(), INVOICE_STYLE, STATUS_STYLE, VERIFICATION_ICON, VERIFICATION_STYLE (+23 more)

### Community 42 - "devDependencies"
Cohesion: 0.06
Nodes (33): jest, ts-jest, ts-node, ts-node-dev, @types/bcryptjs, @types/compression, @types/cors, @types/express (+25 more)

### Community 43 - "fees/services.py"
Cohesion: 0.12
Nodes (19): Concession, Kind, Meta, Status, apply_concessions(), approved_concessions(), cancel_concession(), cancel_invoice() (+11 more)

### Community 44 - "Message.ts"
Cohesion: 0.18
Nodes (13): IMessage, Message, messageSchema, MessageStatus, MessageType, basicReply(), generateLocalLearnedReply(), normalize() (+5 more)

### Community 46 - "OutgoingMessage"
Cohesion: 0.07
Nodes (37): OptOutAdmin, OutgoingMessageAdmin, OptOut, Meta, OutgoingMessage, Kind, Meta, Status (+29 more)

### Community 47 - "toast.tsx"
Cohesion: 0.23
Nodes (13): @radix-ui/react-toast@^1.2.14, Toast, ToastAction, ToastActionElement, ToastClose, ToastDescription, ToastProps, ToastTitle (+5 more)

### Community 48 - "form.tsx"
Cohesion: 0.13
Nodes (18): @radix-ui/react-label@^2.1.7, @radix-ui/react-slot@^1.2.3, react-hook-form@^7.61.1, FormControl, FormDescription, FormFieldContext, FormFieldContextValue, FormItem (+10 more)

### Community 50 - "auth.controller.ts"
Cohesion: 0.06
Nodes (42): @hapi/boom, @hapi/boom@^10.0.1, createApiKey(), deleteApiKey(), changePassword(), COOKIE_OPTIONS, getAICreditStatus(), login() (+34 more)

### Community 51 - "as_user"
Cohesion: 0.13
Nodes (20): create_test(), test_marks_above_maximum_are_refused(), test_subject_teacher_enters_and_publishes_marks(), test_teacher_cannot_create_tests_for_subjects_they_do_not_teach(), test_teachers_only_see_their_own_subjects(), as_user(), grade_for(), test_class_result_sheet() (+12 more)

### Community 53 - "pagination.tsx"
Cohesion: 0.09
Nodes (24): @radix-ui/react-alert-dialog@^1.1.14, react-day-picker@^8.10.1, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter(), AlertDialogHeader() (+16 more)

### Community 54 - "reminder.service.ts"
Cohesion: 0.16
Nodes (26): cancel(), update(), Contact, cancelTask(), createReminderFromMessage(), createSendMessage(), deliveryJid(), directPhoneContact() (+18 more)

### Community 55 - "io"
Cohesion: 0.13
Nodes (24): test_admission_register_lists_everyone_in_number_order(), test_id_cards_print_with_and_without_photos(), open_seat(), test_claims_are_capped_at_the_lower_of_state_amount_and_class_fee(), test_ending_a_seat_brings_fees_back_and_it_can_be_reopened(), test_free_seat_ends_after_class_8(), test_seat_marks_the_child_and_no_invoice_is_raised(), admin() (+16 more)

### Community 56 - "StaffMember"
Cohesion: 0.05
Nodes (20): StaffMember, ApplySerializer, AssignSerializer, DateQuerySerializer, DecideSerializer, LeaveSerializer, Meta, LeaveTypeSerializer (+12 more)

### Community 57 - "MemorySafeModeStore"
Cohesion: 0.14
Nodes (4): defaultState(), MemorySafeModeStore, PhoneState, todayUtc()

### Community 58 - "test_promotion.py"
Cohesion: 0.18
Nodes (16): final_class(), send(), test_a_student_cannot_be_moved_twice(), test_capacity_is_respected(), test_copy_sections_keeps_existing_ones(), test_nothing_is_saved_when_one_row_is_wrong(), test_old_session_registers_still_list_promoted_children(), test_only_managers_can_promote() (+8 more)

### Community 59 - "message.service.ts"
Cohesion: 0.09
Nodes (38): fileFilter(), sendAudio(), sendButton(), sendDocument(), sendImage(), sendSlider(), sendText(), sendVideo() (+30 more)

### Community 60 - "App.tsx"
Cohesion: 0.10
Nodes (30): PhotoReel(), ReelButton(), PublicLayout(), SchoolName(), StaffLayout(), DialogTitle, apiUrl(), applyColour() (+22 more)

### Community 61 - "academics/models.py"
Cohesion: 0.04
Nodes (58): Section, Meta, CopySectionsSerializer, _Pair, PromoteSerializer, PromotionRowSerializer, PromotionStudentSerializer, TargetSectionSerializer (+50 more)

### Community 62 - "HeroScene.tsx"
Cohesion: 0.14
Nodes (19): canRun3D(), Hero3D(), HeroFallback(), cube(), HeroScene, blockFace(), build(), block() (+11 more)

### Community 63 - "safemode/index.ts"
Cohesion: 0.24
Nodes (13): safeModeErrorHandler(), SafeModeError, SafeModeErrorCode, computeNextTier(), getTierConfig(), LINK_REGEX, SENDING_WINDOW_END_UTC, SENDING_WINDOW_START_UTC (+5 more)

### Community 64 - "make_user"
Cohesion: 0.16
Nodes (10): make_user(), User, Role, test_login_returns_tokens_and_capabilities(), test_logout_blacklists_refresh_token(), test_principal_cannot_create_or_reset_administrators(), test_reset_password_forces_a_change(), test_staff_cannot_deactivate_themselves() (+2 more)

### Community 65 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, allowImportingTsExtensions, baseUrl, isolatedModules, jsx, lib, module, moduleDetection (+12 more)

### Community 66 - "compilerOptions"
Cohesion: 0.10
Nodes (20): compilerOptions, declaration, declarationMap, emitDecoratorMetadata, esModuleInterop, experimentalDecorators, forceConsistentCasingInFileNames, lib (+12 more)

### Community 67 - "templates.py"
Cohesion: 0.15
Nodes (21): send(), _about(), admission_status_changed(), admission_submitted(), attendance_absent(), custom_message(), _date(), fee_payment_received() (+13 more)

### Community 68 - "test_rate_limits.py"
Cohesion: 0.25
Nodes (6): client_ip(), attempts(), test_audit_address_is_the_one_our_proxy_saw(), test_changing_the_forwarded_header_does_not_reset_the_login_limit(), test_different_visitors_have_their_own_limit(), test_limit_counts_are_kept_in_the_database()

### Community 69 - "staffing/tests.py"
Cohesion: 0.13
Nodes (28): StaffAttendance, Meta, Status, apply(), casual(), member(), next_week(), office() (+20 more)

### Community 70 - "Panel"
Cohesion: 0.09
Nodes (28): Panel(), TimetableGrid(), ATTENDANCE_LABELS, WEEKDAYS, ChildAttendance, ChildFees, ChildMark, FeeAmount (+20 more)

### Community 71 - "test_diary.py"
Cohesion: 0.20
Nodes (16): Homework, Kind, Meta, diary_url(), post(), test_a_marked_post_is_kept_unless_the_principal_deletes_it(), test_another_family_sees_nothing(), test_attachments() (+8 more)

### Community 72 - "fees/admin.py"
Cohesion: 0.12
Nodes (15): ConcessionAdmin, FeeAmountInline, FeeHeadAdmin, InstallmentAdmin, InvoiceAdmin, LineInline, PaymentAdmin, PaymentInline (+7 more)

### Community 73 - "tables.py"
Cohesion: 0.04
Nodes (41): _results(), bands(), percent(), ExamTerm, Meta, GradeBand, Meta, ReportCardEntry (+33 more)

### Community 74 - "outbox.py"
Cohesion: 0.13
Nodes (9): Command, due_messages(), _failed(), in_quiet_hours(), queue(), _redact(), send_one(), _sent_today() (+1 more)

### Community 75 - "server/package.json"
Cohesion: 0.11
Nodes (18): @types/cookie-parser, @types/swagger-jsdoc, @types/swagger-ui-express, @types/uuid, author, description, @types/cookie-parser@^1.4.7, @types/swagger-jsdoc@^6.0.4 (+10 more)

### Community 76 - "RandomPath"
Cohesion: 0.22
Nodes (6): ExpenseCategory, Meta, CancelExpenseSerializer, ExpenseCategorySerializer, Meta, CategoryViewSet

### Community 77 - "components.json"
Cohesion: 0.12
Nodes (16): aliases, components, hooks, lib, ui, utils, rsc, $schema (+8 more)

### Community 78 - "compilerOptions"
Cohesion: 0.12
Nodes (15): compilerOptions, allowImportingTsExtensions, isolatedModules, lib, module, moduleDetection, moduleResolution, noEmit (+7 more)

### Community 79 - "Notice"
Cohesion: 0.14
Nodes (8): NoticeAdmin, Notice, Audience, Meta, NoticeSerializer, Meta, test_teacher_cannot_edit_someone_elses_notice(), test_teacher_posts_only_to_parents_of_own_sections()

### Community 80 - "ask"
Cohesion: 0.33
Nodes (6): ask(), ask_yes(), choice(), explain(), pattern(), whole_number()

### Community 81 - "whatsapp.py"
Cohesion: 0.12
Nodes (11): summary(), test_http_client_talks_to_the_blastup_api(), qr_view(), reconnect_view(), status_view(), _call(), qr_code(), reconnect() (+3 more)

### Community 82 - "carousel.tsx"
Cohesion: 0.15
Nodes (15): embla-carousel-react@^8.6.0, Carousel, CarouselApi, CarouselContent, CarouselContext, CarouselContextProps, CarouselItem, CarouselNext (+7 more)

### Community 83 - "attach_photos"
Cohesion: 0.18
Nodes (4): photos_from_zip(), _json_list(), StudentImportView, StudentPhotoImportView

### Community 84 - "parent.py"
Cohesion: 0.07
Nodes (24): HomeworkAdmin, HomeworkAttachment, Meta, HomeworkMessage, Meta, HomeworkRecord, Meta, Status (+16 more)

### Community 85 - "test_setup_wizard.py"
Cohesion: 0.19
Nodes (8): answer(), repo(), test_dry_run_as_root_only_shows_commands(), test_first_run_writes_settings(), test_not_saving_changes_nothing(), test_running_again_keeps_secrets_and_other_settings(), test_school_answers_file_suggests_the_answers(), wizard()

### Community 86 - "Guardian"
Cohesion: 0.24
Nodes (7): GuardianAdmin, StudentAdmin, StudentGuardianInline, StudentGuardian, Meta, StudentGuardianSerializer, Meta

### Community 87 - "SchoolProfile"
Cohesion: 0.05
Nodes (42): _d(), pdf(), _card(), id_cards_pdf(), _photo(), _wrap(), _d(), tc_pdf() (+34 more)

### Community 88 - "test_captcha.py"
Cohesion: 0.20
Nodes (3): readable(), solve(), test_application_needs_a_pass_used_once()

### Community 89 - "as_api_errors"
Cohesion: 0.19
Nodes (6): CopySectionsView, _PromotionBase, PromotionOverviewSerializer, PromotionView, UndoPromotionView, as_api_errors()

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

### Community 94 - "SchoolClass"
Cohesion: 0.08
Nodes (19): SchoolClass, Meta, Command, Person, run(), test_accept_defaults_stops_at_a_missing_answer(), test_green_valley_from_its_answers_file_without_questions(), test_lotus_kids_interactively() (+11 more)

### Community 95 - "SchoolProfileSerializer"
Cohesion: 0.21
Nodes (3): SchoolProfileSerializer, Meta, SchoolProfileView

### Community 96 - "json"
Cohesion: 0.23
Nodes (8): GalleryPhoto, Meta, _base_url(), _class_range(), _head(), page(), robots(), sitemap()

### Community 97 - "widget.js"
Cohesion: 0.24
Nodes (3): addMessage(), buildLeadForm(), setOpen()

### Community 98 - "setup_school.py"
Cohesion: 0.17
Nodes (10): check_amount(), check_date(), class_code(), installment_plan(), parse_amount(), parse_date(), rupees(), session_name() (+2 more)

### Community 99 - "LKMS school management system"
Cohesion: 0.28
Nodes (7): postgres service (postgres:16), LKMS build plan (5 phases), Frontend SPA HTML shell (root + main.tsx), acharya base repository (frankmathewsajan/acharya), Django + DRF backend, LKMS school management system, React + TypeScript + Vite frontend

### Community 100 - "UPI QR payment with staff verification"
Cohesion: 0.22
Nodes (8): Acharya Multi-School Management System, Category-Based Fee Management, Multi-School Admission Workflow, Role-Based Dashboards, lkms-fee-reminders.timer (10:00 daily), Signed pay link (/pay/<token>), send_fee_reminders command, Parent portal

### Community 101 - "Invoice and receipt numbering"
Cohesion: 0.22
Nodes (9): TC number format, Transfer certificate (TC), Concession, Fee head, Installment, Invoice and receipt numbering, Role permissions (core/permissions.py), Principal/admin dashboard (+1 more)

### Community 102 - "whatsapp-report.service.ts"
Cohesion: 0.18
Nodes (15): DeliveryStatus, historyEntrySchema, IReminder, Reminder, ReminderActionType, reminderSchema, ReminderStatus, campaignReport() (+7 more)

### Community 103 - "test_after_promotion.py"
Cohesion: 0.24
Nodes (17): promote_both(), test_leave_can_still_be_asked_and_decided(), test_messages_still_reach_promoted_and_detained_children(), test_records_can_still_be_printed(), test_register_shows_the_class_being_attended_not_the_next_one(), ask(), school_day(), test_leave_dates_are_checked() (+9 more)

### Community 104 - "WhatsApp alerts"
Cohesion: 0.29
Nodes (7): JWT Authentication, School-wide CSV reports, Daily attendance register, Notices, Teacher portal (My classes), Timetable and bell times, WhatsApp alerts

### Community 105 - "Admission workflow (submitted to admitted)"
Cohesion: 0.32
Nodes (6): Admission (S.R.) number, Admission workflow (submitted to admitted), Audit log, Public admissions API (apply/track/documents), Bulk student import (import_students), Sample .xlsx template

### Community 106 - "conftest.py"
Cohesion: 0.18
Nodes (9): application_data(), client_for(), _client(), _isolated(), public(), section(), seeded(), marked() (+1 more)

### Community 108 - "admissions/admin.py"
Cohesion: 0.22
Nodes (8): AdmissionApplicationAdmin, DocumentInline, DocumentTypeAdmin, HistoryInline, ApplicationStatusChange, Meta, StatusChangeSerializer, Meta

### Community 109 - "Board/school format checklist"
Cohesion: 0.38
Nodes (7): Board/school format checklist, Co-scholastic areas (CO_SCHOLASTIC_AREAS), Grade scale placeholder, RBSE / Shala Darpan (Rajasthan board), Exam term, Report card, Tests and marks

### Community 111 - "certificates/tests.py"
Cohesion: 0.24
Nodes (10): request_tc(), test_date_of_birth_in_words(), test_office_can_withdraw_a_request_but_not_an_issued_tc(), test_office_requests_and_principal_issues(), test_one_tc_per_student_and_cancelling_restores_the_student(), test_teachers_and_accountants_cannot_see_tcs(), test_unpaid_fees_block_the_tc_unless_the_principal_gives_a_reason(), date_words() (+2 more)

### Community 112 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, build:dev, dev, lint, preview, typecheck

### Community 113 - "Expense"
Cohesion: 0.19
Nodes (7): Expense, Meta, Mode, Status, cancel(), financial_year(), record()

### Community 115 - "Setup wizard (deploy/setup_wizard.py)"
Cohesion: 0.70
Nodes (5): Answers file (school.json), manage.py setup_school, Setup wizard (deploy/setup_wizard.py), Green Valley sample CBSE school answers, Lotus Kids School answers

### Community 116 - "os"
Cohesion: 0.12
Nodes (3): env_bool(), env_list(), main()

### Community 117 - "ApplicationDocument"
Cohesion: 0.22
Nodes (8): ApplicationDocument, Meta, Verification, DocumentSerializer, Meta, VerifySerializer, verify_document(), DocumentViewSet

### Community 118 - "PublicDocumentSerializer"
Cohesion: 0.22
Nodes (8): DocumentUploadSerializer, PublicDocumentSerializer, Meta, TrackSerializer, add_document(), PublicDocumentUploadView, PublicTrackView, _upload()

### Community 119 - "class-variance-authority"
Cohesion: 0.21
Nodes (11): class-variance-authority@^0.7.1, @radix-ui/react-toggle@^1.1.9, @radix-ui/react-toggle-group@^1.1.10, ToggleGroup, ToggleGroupContext, ToggleGroupItem, Toggle, toggleVariants (+3 more)

### Community 120 - "attendance/tests.py"
Cohesion: 0.53
Nodes (8): payload(), school_day(), test_class_teacher_marks_and_corrects_attendance(), test_future_dates_and_old_dates_are_refused_for_teachers(), test_month_summary(), test_students_from_other_sections_are_refused(), test_subject_teacher_can_view_but_not_mark(), test_teacher_of_another_class_cannot_see_the_register()

### Community 122 - "push/tests.py"
Cohesion: 0.08
Nodes (28): family(), PushMessage, Status, PushSubscription, Meta, send_due(), send_one(), absent() (+20 more)

### Community 123 - "AppSetup.tsx"
Cohesion: 0.13
Nodes (27): AppSetup(), KEY, tokens, AuthContext, AuthState, TokenPair, useChildren(), current() (+19 more)

### Community 124 - "test_expenses.py"
Cohesion: 0.15
Nodes (20): accountant(), add(), category(), data(), pay(), principal(), test_bad_entries_are_refused(), test_bill_is_stored_privately_and_viewing_is_logged() (+12 more)

### Community 125 - "OutgoingMessageSerializer"
Cohesion: 0.33
Nodes (4): retry(), OutgoingMessageSerializer, Meta, OutgoingMessageViewSet

### Community 126 - "service.py"
Cohesion: 0.07
Nodes (11): Command, _message(), _page(), queue(), welcome(), EndpointSerializer, _logo(), PublicKeySerializer (+3 more)

### Community 127 - "PeriodSlot"
Cohesion: 0.20
Nodes (5): PeriodSlot, Meta, test_only_one_current_session(), test_teacher_sees_only_own_sections_and_timetable(), test_timetable_refuses_a_teacher_in_two_places_at_once()

### Community 129 - "AdmissionApplication"
Cohesion: 0.20
Nodes (4): AdmissionApplication, Meta, Status, test_form_filled_by_a_bot_is_refused()

### Community 130 - "keys.py"
Cohesion: 0.23
Nodes (6): _b64(), _derive(), private_key(), public_key(), deliver(), test_public_key_is_stable_and_follows_the_secret()

### Community 131 - "drawer.tsx"
Cohesion: 0.22
Nodes (8): vaul@^0.9.9, DrawerContent, DrawerDescription, DrawerFooter(), DrawerHeader(), DrawerOverlay, DrawerTitle, vaul

### Community 132 - "campaign.service.ts"
Cohesion: 0.07
Nodes (37): createCampaign(), deleteCampaign(), getCampaign(), getCampaignLogs(), listCampaigns(), reCampaign(), Campaign, campaignSchema (+29 more)

### Community 133 - "captcha.py"
Cohesion: 0.17
Nodes (7): _answer_hash(), new_challenge(), _picture(), _use_once(), verify_answer(), UsedCaptcha, whatsapp_values()

### Community 134 - "Lotus Kids School Fee UPI QR Code (example)"
Cohesion: 1.00
Nodes (3): Lotus Kids School Fee UPI QR Code (example), Lotus Kids Education Society (UPI merchant), UPI Scan & Pay Fee Payment

### Community 135 - "core/models.py"
Cohesion: 0.07
Nodes (21): Migration, RandomPath, apply_late_fees(), fee_for(), waive(), Command, rule(), set_days_overdue() (+13 more)

### Community 136 - "check"
Cohesion: 0.30
Nodes (11): check(), fail(), take(), _choice(), _date(), _email(), _gender(), _mobile() (+3 more)

### Community 137 - "template_workbook"
Cohesion: 0.18
Nodes (3): template_workbook(), Relationship, Command

### Community 139 - "portal/tests.py"
Cohesion: 0.09
Nodes (15): code_from_log(), sign_in(), test_code_works_once_and_expires(), test_parent_accounts_cannot_use_staff_login(), test_parent_cannot_use_staff_pages_or_other_children(), test_parent_fees_show_pay_link_and_receipts(), test_parent_signs_in_with_a_code_and_sees_both_children(), test_teachers_cannot_issue_parent_codes() (+7 more)

### Community 167 - "AuditLog"
Cohesion: 0.09
Nodes (16): AuditLogAdmin, SchoolProfileAdmin, AuditLog, Meta, AuditLogSerializer, Meta, GalleryPhotoSerializer, Meta (+8 more)

### Community 168 - "export"
Cohesion: 0.05
Nodes (28): RegisterView, download(), workbook(), ApaarConsentAdmin, UdiseProfileAdmin, ApaarConsent, Decision, Meta (+20 more)

### Community 169 - "record"
Cohesion: 0.04
Nodes (17): record(), GalleryViewSet, GradeBandViewSet, AttachmentUploadSerializer, RegisterSerializer, ReplySerializer, _day(), HomeworkViewSet (+9 more)

### Community 170 - "ExpenseSerializer"
Cohesion: 0.18
Nodes (4): ExpenseSerializer, Meta, _csv_safe(), ExpenseViewSet

### Community 172 - "Homework diary for parents"
Cohesion: 0.33
Nodes (5): Approaches, Decisions, Homework diary for parents, Intent, Not doing

### Community 173 - "list_backups"
Cohesion: 0.10
Nodes (10): list_backups(), prune(), _stamp(), status(), to_keep(), backup_status(), BackupStatusSerializer, Command (+2 more)

### Community 174 - "security.ts"
Cohesion: 0.18
Nodes (9): cors, express-mongo-sanitize, helmet, hpp, cors@^2.8.5, express-mongo-sanitize@^2.2.0, helmet@^7.1.0, hpp@^0.2.3 (+1 more)

### Community 175 - "run"
Cohesion: 0.22
Nodes (7): attach_photos(), _create_student(), _index_of(), _photo_key(), _photo_stem(), prepare_photo(), run()

### Community 177 - "Student records and certificates: design"
Cohesion: 0.40
Nodes (4): Approaches, Decisions (open to correction), Sources, Student records and certificates: design

### Community 178 - "migrate-safemode.ts"
Cohesion: 0.29
Nodes (4): IS_EXECUTE, localEnv, Recommendation, rootEnv

### Community 180 - "ApplicationFormSerializer"
Cohesion: 0.25
Nodes (4): ApplicationFormSerializer, Meta, PublicApplyView, require()

### Community 181 - "Concessions.tsx"
Cohesion: 0.25
Nodes (7): CONCESSION_STATUS_LABELS, AcademicSession, Concession, FeeHead, StudentListItem, ConcessionCard(), describe()

### Community 183 - "academics/admin.py"
Cohesion: 0.43
Nodes (6): AcademicSessionAdmin, EnrollmentAdmin, SchoolClassAdmin, SectionAdmin, TeachingAssignmentAdmin, TimetableEntryAdmin

### Community 184 - "Subject"
Cohesion: 0.25
Nodes (4): Subject, Meta, current_session_dates(), seed_reference_data()

### Community 185 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, dev, format, lint, seed, start, test

### Community 186 - "notifications.py"
Cohesion: 0.21
Nodes (11): _children(), _label(), never_breaks(), on_marked(), on_posted(), on_reply(), post_url(), _send() (+3 more)

### Community 187 - ".periods"
Cohesion: 0.50
Nodes (3): bell_times(), check_time(), parse_time()

### Community 189 - "School expense book: design"
Cohesion: 0.33
Nodes (5): Approaches, Intent, Not included, Rules, School expense book: design

### Community 190 - "scroll-area.tsx"
Cohesion: 0.50
Nodes (4): @radix-ui/react-scroll-area@^1.2.9, ScrollArea, ScrollBar, @radix-ui/react-scroll-area

### Community 193 - "Student records and certificates"
Cohesion: 0.40
Nodes (4): Certificates and register, RTE seats, Student records and certificates, UDISE+ and APAAR

### Community 195 - "Late fees, fee reminders and parent messaging"
Cohesion: 0.40
Nodes (4): Approaches, Decisions, Intent, Late fees, fee reminders and parent messaging

### Community 198 - "Staff attendance, leave and substitutes"
Cohesion: 0.50
Nodes (3): Choices made, Rules, Staff attendance, leave and substitutes

## Knowledge Gaps
- **16 isolated node(s):** `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data`, `TC number format`, `Concession` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1480 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **83 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SchoolProfile` connect `SchoolProfile` to `school_upi_qr`, `django_db`, `Command`, `users/views.py`, `portal/views.py`, `Invoice`, `bulk_import.py`, `upi.py`, `fees/views.py`, `Enrollment`, `Student`, `fees/services.py`, `academics/models.py`, `templates.py`, `test_diary.py`, `test_captcha.py`, `SchoolClass`, `SchoolProfileSerializer`, `json`, `setup_school.py`, `students/tests.py`, `service.py`, `AdmissionApplication`, `captcha.py`, `core/models.py`, `template_workbook`, `AuditLog`, `export`, `run`, `notifications.py`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **What connects `lkms-backend`, `Role-Based Dashboards`, `seed_lkms_defaults placeholder data` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `toast` be split into smaller, more focused modules?**
  _Cohesion score 0.05853658536585366 - nodes in this community are weakly interconnected._
- **Should `whatsapp.service.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Should `todayISO` be split into smaller, more focused modules?**
  _Cohesion score 0.13306451612903225 - nodes in this community are weakly interconnected._
- **Should `cn` be split into smaller, more focused modules?**
  _Cohesion score 0.04432284541723666 - nodes in this community are weakly interconnected._
- **Should `command.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11255411255411256 - nodes in this community are weakly interconnected._