from datetime import date, timedelta
from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    posted_by = serializers.CharField(source='posted_by.id', read_only=True)
    posted_by_username = serializers.CharField(source='posted_by.username', read_only=True)
    posted_by_name = serializers.SerializerMethodField()
    posted_by_profile = serializers.SerializerMethodField()
    claims_count = serializers.SerializerMethodField()
    image_display_url = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = [
            'id',
            'title',
            'item_type',
            'category',
            'status',
            'description',
            'location',
            'campus_area',
            'date_lost_or_found',
            'primary_color',
            'brand',
            'latitude',
            'longitude',
            'image_url',
            'image',
            'image_display_url',
            'contact_email',
            'contact_phone',
            'secret_verification_question',
            'posted_by',
            'posted_by_username',
            'posted_by_name',
            'posted_by_profile',
            'claims_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'posted_by', 'created_at', 'updated_at']

    def validate_title(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Item title must be at least 2 characters.")
        return cleaned

    def validate_description(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) < 5:
            raise serializers.ValidationError("Please provide a description of at least 5 characters.")
        return cleaned

    def validate_location(self, value):
        cleaned = (value or '').strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Please specify where the item was lost or found.")
        return cleaned

    def validate_date_lost_or_found(self, value):
        if value > date.today() + timedelta(days=1):
            raise serializers.ValidationError("Date lost or found cannot be in the future.")
        return value

    def validate_image_url(self, value):
        cleaned = (value or '').strip()
        if not cleaned:
            return ''
        if not (
            cleaned.startswith('http://')
            or cleaned.startswith('https://')
            or cleaned.startswith('data:image/')
        ):
            raise serializers.ValidationError("Image URL must be a valid http(s) URL or uploaded image.")
        return cleaned

    def create(self, validated_data):
        validated_data['status'] = 'OPEN'
        return super().create(validated_data)

    def get_posted_by_name(self, obj):
        if obj.posted_by:
            full_name = f"{obj.posted_by.first_name} {obj.posted_by.last_name}".strip()
            return full_name if full_name else obj.posted_by.username
        return 'Anonymous'

    def get_posted_by_profile(self, obj):
        if obj.posted_by and hasattr(obj.posted_by, 'profile'):
            p = obj.posted_by.profile
            return {
                'department': p.department,
                'campus_location': p.campus_location,
                'avatar_url': p.avatar_url,
            }
        return None

    def get_claims_count(self, obj):
        return obj.claims.count() if hasattr(obj, 'claims') else 0

    def get_image_display_url(self, obj):
        request = self.context.get('request')
        if obj.image:
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return obj.image_url if obj.image_url else None
