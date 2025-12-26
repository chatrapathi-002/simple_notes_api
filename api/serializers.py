from rest_framework import serializers
from api.models import Notes, Tags

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tags
        fields = ['id', 'name']
        read_only_fields = ["id"]

    def validate_name(self, attrs):
        request = self.context.get("request")
        user = request.user if request else None
        if Tags.objects.filter(name=attrs, user=user).exists():
            raise serializers.ValidationError("Tag with this name already exists for the user.")
        return attrs

class NoteSerializer(serializers.ModelSerializer):
    tags = TagSerializer(read_only=True)
    tag_id = serializers.PrimaryKeyRelatedField(queryset=Tags.objects.all(), source='tags', write_only=True, required=False, allow_null=True)
    class Meta:
        model = Notes
        fields = ['id','title', 'content', 'tags', 'tag_id']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request:
            self.fields['tag_id'].queryset = Tags.objects.filter(user=request.user)