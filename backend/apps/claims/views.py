from bson import ObjectId
from bson.errors import InvalidId
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Claim
from .serializers import ClaimSerializer, ClaimCreateSerializer
from apps.notifications.models import Notification


def _validate_object_id(pk):
    try:
        ObjectId(str(pk))
    except (InvalidId, TypeError, ValueError):
        raise Http404("Invalid ID.")


class ClaimListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ClaimCreateSerializer
        return ClaimSerializer

    def get_queryset(self):
        user = self.request.user
        params = self.request.query_params

        # Filter received claims (claims on items posted by me)
        if params.get('type') == 'received':
            return Claim.objects.filter(item__posted_by=user).select_related(
                'item', 'claimant', 'claimant__profile'
            )

        # Filter item specific
        item_id = params.get('item_id')
        if item_id:
            try:
                ObjectId(str(item_id))
            except (InvalidId, TypeError, ValueError):
                return Claim.objects.none()
            return Claim.objects.filter(item_id=item_id).filter(
                Q(claimant=user) | Q(item__posted_by=user)
            ).select_related('item', 'claimant', 'claimant__profile')

        # Default: claims made by this user
        return Claim.objects.filter(claimant=user).select_related(
            'item', 'claimant', 'claimant__profile'
        )

    def perform_create(self, serializer):
        claim = serializer.save(claimant=self.request.user)
        item = claim.item
        claimant = self.request.user
        if item.posted_by and item.posted_by != claimant:
            claimant_display = f"{claimant.first_name} {claimant.last_name}".strip() or claimant.username
            Notification.objects.create(
                recipient=item.posted_by,
                actor=claimant,
                notification_type='CLAIM_SUBMITTED',
                title=f"Claim Request: {item.title}",
                message=f"{claimant_display} has submitted a claim for your {item.item_type.lower()} item: {item.title}.",
                item=item,
                claim=claim,
            )


class ClaimDetailView(generics.RetrieveAPIView):
    queryset = Claim.objects.all()
    serializer_class = ClaimSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Claim.objects.all()
        return Claim.objects.filter(Q(claimant=user) | Q(item__posted_by=user))

    def get_object(self):
        _validate_object_id(self.kwargs.get(self.lookup_field))
        return super().get_object()


class ClaimStatusUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        _validate_object_id(pk)
        claim = get_object_or_404(Claim, pk=pk)
        item = claim.item

        # Users cannot approve or reject their own claims
        if claim.claimant == request.user:
            return Response(
                {"detail": "You cannot approve or reject your own claim."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check that user is the one who posted the item or staff
        if item.posted_by != request.user and not request.user.is_staff:
            return Response(
                {"detail": "Only the person who reported this item can review and approve claims."},
                status=status.HTTP_403_FORBIDDEN
            )

        new_status = request.data.get('status')
        owner_notes = request.data.get('owner_notes', claim.owner_notes)

        if new_status not in ['APPROVED', 'REJECTED']:
            return Response(
                {"detail": "Invalid status. Must be APPROVED or REJECTED."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if claim.status != 'PENDING':
            return Response(
                {"detail": f"This claim has already been {claim.status.lower()}."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status == 'APPROVED' and item.claims.filter(status='APPROVED').exclude(pk=claim.pk).exists():
            return Response(
                {"detail": "Another claim for this item has already been approved."},
                status=status.HTTP_400_BAD_REQUEST
            )

        claim.status = new_status
        claim.owner_notes = owner_notes
        claim.save()

        reviewer_display = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username

        if new_status == 'APPROVED':
            item.status = 'RESOLVED'
            item.save()

            Notification.objects.create(
                recipient=claim.claimant,
                actor=request.user,
                notification_type='CLAIM_APPROVED',
                title=f"Claim Approved: {item.title}",
                message=f"Your claim for {item.title} has been approved by {reviewer_display}.",
                item=item,
                claim=claim,
            )

            # Reject any other pending claims on the same item and notify those claimants
            other_pending = item.claims.filter(status='PENDING').exclude(pk=claim.pk)
            for other in other_pending:
                other.status = 'REJECTED'
                other.owner_notes = 'Another claim was verified and approved for this item.'
                other.save()
                Notification.objects.create(
                    recipient=other.claimant,
                    actor=request.user,
                    notification_type='CLAIM_REJECTED',
                    title=f"Claim Closed: {item.title}",
                    message=f"Your claim for {item.title} has been rejected because another claim was approved.",
                    item=item,
                    claim=other,
                )
        elif new_status == 'REJECTED':
            Notification.objects.create(
                recipient=claim.claimant,
                actor=request.user,
                notification_type='CLAIM_REJECTED',
                title=f"Claim Rejected: {item.title}",
                message=f"Your claim for {item.title} has been rejected.",
                item=item,
                claim=claim,
            )

        return Response(ClaimSerializer(claim, context={'request': request}).data)
