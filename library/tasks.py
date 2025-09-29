from celery import shared_task
from .models import Loan
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject="Book Loaned Successfully",
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        pass

@shared_task
def check_overdue_loans():
    overdue_loans = Loan.objects.filter(
        is_returned=False,
        due_date=timezone.now().date()
    )

    for loan in overdue_loans:
        subject = f"Overdue Book reminder: {loan.book.title)"
        message =f"""
        Dear {loan.member.user.username}

        This is a gentle reminder that the book "{loan.book.title}"
        was due on {loan.due_date.strftime('%Y-%m-%d')}.

        Please return the book as soon as possible to avoid late return charges.

        Thank you.

        Regards,
        The Library Team
        """

    send_mail(
        subject=subject,
        message=message
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[loan.member.user.email],
        fail_silently=False
    )

    return f"Sent notification for {len(overdue_loans)} overdue loans."