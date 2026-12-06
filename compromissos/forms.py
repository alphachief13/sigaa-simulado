"""Entrada e validação dos dados do UC01."""

from django import forms
from django.utils import timezone

from .models import Compromisso


class CompromissoForm(forms.ModelForm):
    class Meta:
        model = Compromisso
        fields = ["disciplina", "titulo", "tipo", "prazo", "peso"]
        widgets = {"prazo": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def clean_prazo(self):
        """Recusa prazo no passado.

        Exceção: ``ValidationError`` é ativada quando a data nova é anterior a hoje. O Django a
        trata mostrando a mensagem ao lado do campo, sem gravar nada.
        """
        prazo = self.cleaned_data["prazo"]
        if "prazo" in self.changed_data and prazo < timezone.localdate():
            raise forms.ValidationError("O prazo não pode estar no passado.")
        return prazo
