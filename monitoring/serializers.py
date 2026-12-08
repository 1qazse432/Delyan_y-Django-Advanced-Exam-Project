from rest_framework import serializers
from django.utils import timezone
from assets.models import EnergyAsset
from assets.access import can_contribute_site, can_manage_site
from .models import MeterReading


class MeterReadingSerializer(serializers.ModelSerializer):
    asset_name = serializers.CharField(source="asset.name", read_only=True)
    site_name = serializers.CharField(source="asset.site.name", read_only=True)
    created_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = MeterReading
        fields = (
            "id", "asset", "asset_name", "site_name", "recorded_at", "energy_kwh",
            "voltage_v", "current_a", "power_factor", "notes", "created_by", "created_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "asset_name", "site_name")

    def validate_asset(self, asset):
        request = self.context.get("request")
        if self.instance:
            allowed = bool(request and can_manage_site(request.user, asset.site))
        else:
            allowed = bool(request and can_contribute_site(request.user, asset.site))
        if not allowed:
            raise serializers.ValidationError("Your site role does not allow this meter-reading change.")
        return asset

    def validate_recorded_at(self, value):
        if value > timezone.now():
            raise serializers.ValidationError("A meter reading cannot be recorded in the future.")
        return value

    def validate_voltage_v(self, value):
        if value > 1000:
            raise serializers.ValidationError("Voltage must be below 1,000 V.")
        return value

    def validate_power_factor(self, value):
        if not 0 <= value <= 1:
            raise serializers.ValidationError("Power factor must be between 0 and 1.")
        return value

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
