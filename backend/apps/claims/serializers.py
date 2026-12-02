from bson import ObjectId
from bson.errors import InvalidId
from rest_framework import serializers
from .models import Claim
from apps.items.models import Item


class ClaimSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    item = serializers.CharField(source='item.id', read_only=True)
    claimant = serializers.CharField(source='claimant.id', read_only=True)
    claimant_username = serializers.CharField(source='claimant.username', read_only=True)
    claimant_name = serializers.SerializerMethodField()
    claimant_email = serializers.CharField(source='claimant.email', read_only=True)
    claimant_profile = serializers.SerializerMethodField()
    item_title = serializers.CharField(source='item.title', read_only=True)
    item_type = serializers.CharField(source='item.item_type', read_only=True)
    item_status = serializers.CharField(source='item.status', read_only=True)
    item_category = serializers.CharField(source='item.category', read_only=True)
    item_image_url = serializers.SerializerMethodField()
    item_location = serializers.CharField(source='item.location', read_only=True)
    item_secret_verification_question = serializers.CharField(
        source='item.secret_verification_question', read_only=True, default=''
    )
    item_posted_by_id = serializers.CharField(source='item.posted_by_id', read_only=True)

    class Meta:
        model = Claim
        fields = [
            'id',
            'item',
            'item_title',
            'item_type',
            'item_status',
            'item_category',
            'item_image_url',
            'item_location',
            'item_secret_verification_question',
            'item_posted_by_id',
            'claimant',
            'claimant_username',
            'claimant_name',
            'claimant_email',
            'claimant_profile',
            'status',
            'proof_description',
            'proof_image',
            'proof_image_url',
            'contact_phone',
            'owner_notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'claimant', 'status', 'created_at', 'updated_at']

    def get_claimant_name(self, obj):
        if obj.claimant:
            full = f"{obj.claimant.first_name} {obj.claimant.last_name}".strip()
            return full if full else obj.claimant.username
        return 'Unknown'

    def get_claimant_profile(self, obj):
        if obj.claimant and hasattr(obj.claimant, 'profile'):
            p = obj.claimant.profile
            return {
                'phone': p.phone,
                'department': p.department,
                'campus_location': p.campus_location,
                'avatar_url': p.avatar_url,
            }
        return None

    def get_item_image_url(self, obj):
        if not obj.item:
            return None
        if obj.item.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.item.image.url) if request else obj.item.image.url
        return obj.item.image_url or None


class ClaimCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Claim
        fields = ['id', 'item', 'proof_description', 'proof_image', 'proof_image_url', 'contact_phone']
        read_only_fields = ['id']

    def validate_item(self, value):
        return value

    def validate_proof_description(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) < 5:
            raise serializers.ValidationError(
                "Please provide ownership details or proof explaining why this item belongs to you (at least 5 characters)."
            )
        return cleaned

    def validate(self, attrs):
        item = attrs.get('item')
        request = self.context.get('request')
        user = request.user if request else None

        if item.status in ['CLAIMED', 'RESOLVED', 'CLOSED'] or item.claims.filter(status='APPROVED').exists():
            raise serializers.ValidationError({"detail": "This item has already been claimed or resolved."})

        if user and user.is_authenticated:
            if item.posted_by_id and str(item.posted_by_id) == str(user.id):
                raise serializers.ValidationError({"detail": "You cannot submit a claim for an item you reported."})

            if Claim.objects.filter(item=item, claimant=user, status__in=['PENDING', 'APPROVED']).exists():
                raise serializers.ValidationError({"detail": "You have already submitted an active claim for this item."})

        return attrs

    def to_representation(self, instance):
        return ClaimSerializer(instance, context=self.context).data


class ClaimStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Claim
        fields = ['status', 'owner_notes']
