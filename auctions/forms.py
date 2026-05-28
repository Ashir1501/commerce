from django import forms
from .models import Category, Listing, Bid, Comment

class CreateListingForm(forms.ModelForm):
    custom_category = forms.CharField(label='Custom Category', max_length=100, required=False, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'If no category then provide custom category (Optional)'}))
    class Meta:
        model = Listing
        fields = ['title','description', 'starting_bid', 'img_url', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Enter Title'}),
            'description': forms.Textarea(attrs={'class':'form-control','placeholder':'Provide a description'}),
            'starting_bid': forms.NumberInput(attrs={'class':'form-control','placeholder':'Provide starting bid'}),
            'img_url': forms.URLInput(attrs={'class':'form-control', 'placeholder':'Provide URL (Optional)'}),
            'category': forms.Select(attrs={'class':'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args,**kwargs)

        self.fields['category'].empty_label = "select a category"

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get('category')
        custom_category = cleaned_data.get('custom_category')

        if category and custom_category:
            raise forms.ValidationError("You cannot enter both category and custom-category. Please choose only one.")
        
        return cleaned_data
    
class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ['bid_price']
        labels = {
            'bid_price': "Bid Amount"
        }
        widgets= {
            'bid_price': forms.NumberInput(attrs={'class':'form-control','placeholder':'Enter Bid'})
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        labels = {
            'text':'comment'
        }
        widgets = {
            'text': forms.TextInput(attrs={'class':'form-control','placeholder':'Write a Comment'})
        }