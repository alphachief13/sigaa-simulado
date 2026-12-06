"""Entrada de dados do UC02."""

from django import forms


class PlanoForm(forms.Form):
    minutos = forms.IntegerField(
        label="Quantos minutos você tem hoje?", min_value=1, max_value=480, initial=90
    )
