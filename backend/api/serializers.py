from rest_framework import serializers

class SearchParamsSerializer(serializers.Serializer):
    from_city = serializers.CharField(max_length=100)
    to_city = serializers.CharField(max_length=100)
    departure_date = serializers.CharField(max_length=20)
    return_date = serializers.CharField(required=False, max_length=20)
    trip_type = serializers.ChoiceField(choices=['one-way', 'round-trip'], default='round-trip')
    adults = serializers.IntegerField(min_value=1, max_value=9, default=1)
    children = serializers.IntegerField(min_value=0, max_value=8, default=0)
    infants = serializers.IntegerField(min_value=0, max_value=4, default=0)