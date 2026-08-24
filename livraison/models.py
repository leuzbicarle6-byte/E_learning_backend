from django.db import models
from courses.models import Course
from django.conf import settings

class Livraison(models.Model):
    STATUT_CHOICES = [
        ('PENDING', 'En attente'),
        ('IN_PROGRESS', 'En cours'),
        ('DELIVERED', 'Livrée'),
        ('CANCELLED', 'Annulée'),
    ]
    
    livreur = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='livraisons_effectuees'
    )
    cours = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='livraisons')
    description = models.TextField()
    
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        nom_livreur = f"{self.livreur.first_name} {self.livreur.last_name}" if self.livreur else "Non assigné"
        return f"Livraison #{self.id} - {nom_livreur}"


class LivraisonImage(models.Model):
    livraison = models.ForeignKey(
        Livraison, 
        on_delete=models.CASCADE, 
        related_name='images'
    )
    image = models.ImageField(upload_to='livraisons/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image #{self.id} pour Livraison #{self.livraison_id}"