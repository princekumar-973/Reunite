from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    recipient = serializers.CharField(source='recipient.id', read_only=True)
    item_id = serializers.SerializerMethodField()
    item_title = serializers.CharField(source='item.title', read_only=True, default='')
    item_type = serializers.CharField(source='item.item_type', read_only=True, default='')
    item_image_url = serializers.SerializerMethodField()
    item_secret_verification_question = serializers.CharField(
        source='item.secret_verification_question', read_only=True, default=''
    )
    claim_id = serializers.SerializerMethodField()
    claim_status = serializers.CharField(source='claim.status', read_only=True, default='')
    claim_proof_description = serializers.CharField(source='claim.proof_description', read_only=True, default='')
    actor_username = serializers.CharField(source='actor.username', read_only=True, default='')
    actor_name = serializers.SerializerMethodField()
    actor_email = serializers.CharField(source='actor.email', read_only=True, default='')
    actor_profile = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            'id',
            'recipient',
            'notification_type',
            'title',
            'message',
            'is_read',
            'created_at',
            'item_id',
            'item_title',
            'item_type',
            'item_image_url',
            'item_secret_verification_question',
            'claim_id',
            'claim_status',
            'claim_proof_description',
            'actor_username',
            'actor_name',
            'actor_email',
            'actor_profile',
        ]
        read_only_fields = fields

    def get_item_id(self, obj):
        return str(obj.item_id) if obj.item_id else None

    def get_claim_id(self, obj):
        return str(obj.claim_id) if obj.claim_id else None

    def get_item_image_url(self, obj):
        if not obj.item:
            return None
        if obj.item.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.item.image.url) if request else obj.item.image.url
        return obj.item.image_url or None

    def get_actor_name(self, obj):
        if not obj.actor:
            return ''
        full_name = f"{obj.actor.first_name} {obj.actor.last_name}".strip()
        return full_name if full_name else obj.actor.username

    def get_actor_profile(self, obj):
        if obj.actor and hasattr(obj.actor, 'profile'):
            p = obj.actor.profile
            return {
                'phone': p.phone,
                'department': p.department,
                'campus_location': p.campus_location,
                'avatar_url': p.avatar_url,
            }
        return None
