# it_company/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import (
    Client, Project, Product, Quotation, QuotationLineItem,
    Ticket, TicketComment, Employee
)

# --------------------------
# Client, Project, Product (simple ModelForms)
# --------------------------
class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = '__all__'


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = '__all__'
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'


# --------------------------
# Quotation with inline line items
# --------------------------
class QuotationForm(forms.ModelForm):
    class Meta:
        model = Quotation
        fields = '__all__'
        widgets = {
            'issue_date': forms.DateInput(attrs={'type': 'date'}),
            'valid_until': forms.DateInput(attrs={'type': 'date'}),
        }

# Inline formset for quotation line items
QuotationLineItemFormSet = inlineformset_factory(
    Quotation,
    QuotationLineItem,
    fields=('product', 'description', 'quantity', 'unit_price', 'discount_percent'),
    extra=1,
    can_delete=True,
)


# --------------------------
# Ticket with comment
# --------------------------
class TicketForm(forms.ModelForm):
    comment = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        required=False,
        help_text="Add an initial comment (optional)"
    )

    class Meta:
        model = Ticket
        fields = [
            'client', 'project', 'assigned_to', 'title', 'description',
            'priority', 'category', 'due_date', 'internal_notes'
        ]
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
            # If a comment was provided, create a TicketComment
            comment_text = self.cleaned_data.get('comment')
            if comment_text:
                # Comment author: we assume the current user (employee) is logged in
                # We'll set author_employee in the view.
                pass  # handled in the view
        return instance


class TicketCommentForm(forms.ModelForm):
    class Meta:
        model = TicketComment
        fields = ('message', 'is_internal')
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }