from rest_framework import serializers


class ListOutputMetaSerializer(serializers.Serializer):
    current_page = serializers.IntegerField()
    per_page = serializers.IntegerField()
    total = serializers.IntegerField()


class SetField(serializers.ListField):
    # Outras alternativas:
    # Na view, converter para Set manualmente
    # Utilizar o SerializerMethodField
    def to_internal_value(self, data):
        return set(super().to_internal_value(data))

    def to_representation(self, value):
        return list(super().to_representation(value))


class CreateVideoInputSerializer(serializers.Serializer):
    id = serializers.UUIDField(allow_null=True, required=False)

    title = serializers.CharField(max_length=255)
    description = serializers.CharField()
    launch_year = serializers.IntegerField()
    duration = serializers.DecimalField(max_digits=10, decimal_places=2)
    rating = serializers.CharField()
    opened = serializers.BooleanField(default=False)

    categories = SetField(child=serializers.UUIDField(), allow_empty=True)
    genres = SetField(child=serializers.UUIDField(), allow_empty=True)
    cast_members = SetField(child=serializers.UUIDField(), allow_empty=True)


class CreateVideoOutputSerializer(serializers.Serializer):
    id = serializers.UUIDField()