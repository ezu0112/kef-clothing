from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'category',
            'name',
            'slug',
            'description',
            'price',
            'old_price',
            'image',
            'hover_image',
            'sizes',
            'color',
            'stock',
            'is_new',
            'is_featured',
            'is_active',
            'is_bestseller',
        ]

        labels = {
            'category': 'Ангилал',
            'name': 'Бүтээгдэхүүний нэр',
            'slug': 'URL нэр',
            'description': 'Тайлбар',
            'price': 'Үнэ',
            'old_price': 'Хуучин үнэ',
            'image': 'Үндсэн зураг',
            'hover_image': 'Хоёр дахь зураг',
            'sizes': 'Хэмжээнүүд',
            'color': 'Өнгө',
            'stock': 'Үлдэгдэл',
            'is_new': 'Шинэ бүтээгдэхүүн',
            'is_featured': 'Онцлох бүтээгдэхүүн',
            'is_bestseller': 'Бестселлер',
            'is_active': 'Идэвхтэй',
        }

        widgets = {
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
            'slug': forms.TextInput(
                attrs={'placeholder': 'basic-black-top'}
            ),
            'sizes': forms.TextInput(
                attrs={'placeholder': 'S,M,L,XL'}
            ),
            'price': forms.NumberInput(
                attrs={'min': 1}
            ),
            'stock': forms.NumberInput(
                attrs={'min': 0}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():

            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'

            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'

            else:
                field.widget.attrs['class'] = 'form-control'

    def clean_price(self):

        price = self.cleaned_data['price']

        if price <= 0:
            raise forms.ValidationError(
                'Бүтээгдэхүүний үнэ 0-ээс их байх ёстой.'
            )

        return price

    def clean(self):

        cleaned_data = super().clean()

        price = cleaned_data.get('price')
        old_price = cleaned_data.get('old_price')

        if price is not None and old_price is not None:

            if old_price <= price:
                self.add_error(
                    'old_price',
                    'Хуучин үнэ одоогийн үнээс их байх ёстой.'
                )

        return cleaned_data