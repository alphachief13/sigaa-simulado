"""Entrada de dados do UC02."""

from django import forms


class PlanoForm(forms.Form):
    minutos = forms.IntegerField(
        label="Outro tempo, em minutos", min_value=1, max_value=480, initial=90
    )
