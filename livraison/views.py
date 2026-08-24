from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Livraison
from .serializers import LivraisonSerializer


class LivraisonViewSet(viewsets.ModelViewSet):
    # Utilisation de select_related / prefetch_related pour éviter le problème N+1 requêtes
    queryset = (
        Livraison.objects.all()
        .select_related('livreur', 'cours')
        .prefetch_related('images')
        .order_by('-created_at')
    )
    serializer_class = LivraisonSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        if not (user.is_superuser or user.is_staff):
          queryset = queryset.filter(livreur=user)
        
        statut = self.request.query_params.get('statut')
        if statut:
            queryset = queryset.filter(statut=statut)
        return queryset

    def perform_create(self, serializer):
        # Création de la livraison : le créateur est associé, livreur=None au départ
        serializer.save(livreur=self.request.user, statut='PENDING')

    @action(detail=True, methods=['post'], url_path='accepter')
    def accepter_livraison(self, request, pk=None):
        """Action permettant à un livreur de prendre en charge la livraison."""
        livraison = self.get_object()

        if livraison.statut != 'PENDING':
            return Response(
                {"detail": "Cette livraison n'est plus disponible."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        livraison.livreur = request.user
        livraison.statut = 'IN_PROGRESS'
        livraison.save()

        serializer = self.get_serializer(livraison)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'], url_path='changer-statut')
    def changer_statut(self, request, pk=None):
        """
        Action permettant de mettre à jour le statut
        Exemple de body JSON : {"statut": "DELIVERED"} ou {"statut": "CANCELLED"}
        """
        livraison = self.get_object()
        nouveau_statut = request.data.get('statut')

        statuts_valides = [choice[0] for choice in Livraison.STATUT_CHOICES]

        if nouveau_statut not in statuts_valides:
            return Response(
                {"detail": f"Statut invalide. Choix possibles : {statuts_valides}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        livraison.statut = nouveau_statut
        livraison.save()

        serializer = self.get_serializer(livraison)
        return Response(serializer.data, status=status.HTTP_200_OK)