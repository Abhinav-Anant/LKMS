# Homework diary for parents

## Intent
Parents follow their child's homework in the app: told when it is set, able to look back at all of it, and see
whether it was done and what the teacher said. Abhinav asked for ten things; all are in.

## Decisions
- Teachers mark Done / Incomplete / Not done / Excused. Parents cannot mark.
- Every post notifies the app, with or without the WhatsApp tick. A school setting
  (`homework_evening_summary`, off) collects the day's posts into one notification at 5 PM; a post made after
  5 PM is sent at once.
- An app alert (not WhatsApp) goes to parents when a child is marked Incomplete or Not done, when the teacher's
  comment changes, and when a teacher replies.
- Parent questions are a short thread per child per post, visible to that child's parents and the staff who may
  mark the post. Teachers see a count of unanswered ones; staff have no push notifications.
- "Seen" is recorded when the post is shown in a parent's app.
- A post that has marks or comments can only be deleted by the admin or principal.

## Approaches
Records per child per post are rows created only when something happens (marked, seen, asked), rather than one
row per child when the post is made. It stays small and handles children who join later.

## Not doing
Parents marking homework, WhatsApp alerts for marks, staff push notifications.
