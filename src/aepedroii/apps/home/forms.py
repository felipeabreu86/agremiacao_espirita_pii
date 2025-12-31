from django import forms

# Opções para o campo assunto
ASSUNTO_CHOICES = [
    ("", "Assunto"),
    ("info", "Informações sobre atividades"),
    ("help", "Preciso de ajuda"),
    ("donation", "Doações"),
    ("volunteer", "Quero ser voluntário"),
    ("other", "Outro"),
]


class EmailForm(forms.Form):
    name = forms.CharField(
        label="Nome",
        max_length=100,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Seu nome", "required": True}
        ),
    )

    email = forms.EmailField(
        label="E-mail",
        required=False,
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Seu e-mail"}),
    )

    phone = forms.CharField(
        label="Telefone",
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Seu telefone"}),
    )

    assunto = forms.ChoiceField(
        label="Assunto",
        choices=ASSUNTO_CHOICES,
        widget=forms.Select(attrs={"class": "form-control", "required": True}),
    )

    mensagem = forms.CharField(
        label="Mensagem",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Sua mensagem",
                "required": True,
            }
        ),
    )

    def clean_name(self):
        name = self.cleaned_data["name"]
        words = [w.capitalize() for w in name.split()]
        return " ".join(words)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        phone = cleaned_data.get("phone")

        # Garantir que pelo menos um meio de contato seja fornecido
        if not email and not phone:
            raise forms.ValidationError(
                "Por favor, forneça pelo menos um meio de contato (e-mail ou telefone)."
            )

        return cleaned_data
