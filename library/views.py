from rest_framework import viewsets, status
from rest_framework.response import Response
from datetime import timedelta
from .models import Author, Book, Member, Loan
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    MemberSerializer,
    LoanSerializer,
    ExtendDueDateSerialiizer,
)
from rest_framework.decorators import action
from django.utils import timezone
from .tasks import send_loan_notification


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


# Pagination class
class BookPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    pagination_class = BookPagination

    @action(detail=True, methods=["post"])
    def loan(self, request, pk=None):
        book = self.get_object()
        if book.available_copies < 1:
            return Response(
                {"error": "No available copies."}, status=status.HTTP_400_BAD_REQUEST
            )
        member_id = request.data.get("member_id")
        try:
            member = Member.objects.get(id=member_id)
        except Member.DoesNotExist:
            return Response(
                {"error": "Member does not exist."}, status=status.HTTP_400_BAD_REQUEST
            )
        loan = Loan.objects.create(book=book, member=member)
        book.available_copies -= 1
        book.save()
        send_loan_notification.delay(loan.id)
        return Response(
            {"status": "Book loaned successfully."}, status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"])
    def return_book(self, request, pk=None):
        book = self.get_object()
        member_id = request.data.get("member_id")
        try:
            loan = Loan.objects.get(book=book, member__id=member_id, is_returned=False)
        except Loan.DoesNotExist:
            return Response(
                {"error": "Active loan does not exist."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        loan.is_returned = True
        loan.return_date = timezone.now().date()
        loan.save()
        book.available_copies += 1
        book.save()
        return Response(
            {"status": "Book returned successfully."}, status=status.HTTP_200_OK
        )


class MemberViewSet(viewsets.ModelViewSet):
    queryset = Member.objects.all()
    serializer_class = MemberSerializer


class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer

    @action(detail=True, methods=["post"])
    def extend_due_date(self, request, pk=None):

        loan = self.get_object()

        # check if book loan is overdue
        if loan.due_date < timezone.now().date():
            return Response(
                {"error": "Cannot extend due date for an already overdue book loan."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # if book is not alreaddy overdue

        # validate payload
        seriralizer = ExtendDueDateSerialiizer(data=request.data)
        if not seriralizer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # check if the user is a member of the loan
        if loan.member.user != request.user:
            return Response(
                {"error": "You can only extend a loan if that loan belongs to you."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Extend due date
        additional_days = serializer.validated_data["additional_days"]
        loan_due_date += timedelta(days=additional_days)
        loan.save()

        # return successfull response
        return Response(
            {
                "message": f"The due date of your loan has been extended by {additional_days} days. The new due date is: {loan_due_date}"
            },
            status=status.HTTP_200_OK,
        )
