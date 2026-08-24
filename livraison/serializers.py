from rest_framework import serializers
from .models import Livraison, LivraisonImage

class LivraisonImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = LivraisonImage
        fields = ['id', 'image', 'image_url', 'created_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None


class LivraisonSerializer(serializers.ModelSerializer):
    livreur_first_name = serializers.ReadOnlyField(source='livreur.first_name')
    livreur_last_name = serializers.ReadOnlyField(source='livreur.last_name')
    
    # Inclusion de la liste des images en lecture
    images = LivraisonImageSerializer(many=True, read_only=True)

    class Meta:
        model = Livraison
        fields = [
            'id', 
            'livreur',
            'livreur_first_name',
            'livreur_last_name',
            'cours', 
            'description',
            'images', 
            'statut', 
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ['livreur', 'statut', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Récupération des fichiers images envoyés dans la requête
        request = self.context.get('request')
        images_data = request.FILES.getlist('image') if request else []

        # Création de l'instance Livraison
        livraison = Livraison.objects.create(**validated_data)

        # Création des instances LivraisonImage (limité aux 3 premières au niveau backend)
        for image_file in images_data[:3]:
            LivraisonImage.objects.create(livraison=livraison, image=image_file)

        return livraison