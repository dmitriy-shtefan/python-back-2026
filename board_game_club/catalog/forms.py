from django import forms

from .models import GameReservation, games_with_availability


class GameReservationForm(forms.ModelForm):
    class Meta:
        model = GameReservation
        fields = ("game",)
        labels = {"game": "Настільна гра"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["game"].queryset = games_with_availability().filter(
            is_available=True, is_reserved=False
        )
