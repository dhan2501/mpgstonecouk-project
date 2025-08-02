from rest_framework import serializers
from bs4 import BeautifulSoup
from .models import *

def make_image_urls_absolute(html_content, request):
    soup = BeautifulSoup(html_content, "html.parser")
    for img in soup.find_all("img"):
        src = img.get("src")
        if src and src.startswith("/"):
            img["src"] = request.build_absolute_uri(src)
    return str(soup)

# About Page

class AboutUsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AboutUs
        fields = '__all__'

# End About

# Start Product Catalogues Page
class ProductCatalogueSerializer(serializers.ModelSerializer):
    thumbnail_url = serializers.SerializerMethodField()
    pdf_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductCatalogue
        fields = ['id', 'name', 'thumbnail_url', 'pdf_url']

    def get_thumbnail_url(self, obj):
        request = self.context.get('request')
        if obj.thumbnail:
            return request.build_absolute_uri(obj.thumbnail.url)
        return None

    def get_pdf_url(self, obj):
        request = self.context.get('request')
        if obj.pdf_file:
            return request.build_absolute_uri(obj.pdf_file.url)
        return None
    
# End Product Catalogues

class ContactMessageSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField()
    class Meta:
        model = ContactMessage
        fields = ['id', 'name', 'email', 'phone_number', 'message']


class ContactDetailSerializer(serializers.ModelSerializer):
    phones = serializers.SerializerMethodField()
    emails = serializers.SerializerMethodField()

    class Meta:
        model = ContactDetail
        fields = ['phones', 'emails', 'address']

    def get_phones(self, obj):
        return obj.get_phone_list()

    def get_emails(self, obj):
        return obj.get_email_list()
    

class ProductReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = '__all__'

        
class LegalPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = LegalstaticPage
        fields = ['page_type', 'content']


class PageMetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PageMeta
        fields = [
            'page',
            'meta_title',
            'meta_description',
            'meta_image',
            'meta_keywords', 
            'og_title',
            'og_description',
            'twitter_title',
            'twitter_description',
            'canonical_url',
            'robots_tag',
            'publisher',
        ]




class HomePageContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomePageContent
        fields = '__all__'


# class BlogCategorySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = BlogCategory
#         fields = ['id', 'name', 'slug']

# class BlogTagSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = BlogTag
#         fields = ['id', 'name', 'slug']
