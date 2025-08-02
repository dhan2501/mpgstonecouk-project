from django.shortcuts import render, HttpResponse
from core.models import *
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
# from rest_framework.decorators import api_view
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status, generics
from django.views.decorators.csrf import csrf_exempt
# from .serializers import ProductReviewSerializer
# from  core.serializers import ProductSerializer, ProductReviewSerializer

from rest_framework.views import APIView
from .serializers import *
from django.utils.timezone import now

from django.views.decorators.http import require_GET
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from bs4 import BeautifulSoup
from django.http import JsonResponse

# Create your views here.



# Show  image browser
from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.utils._os import safe_join
from pathlib import Path
import mimetypes
import os

@staff_member_required
def ckeditor_latest_first(request):
    """
    Custom CKEditor browse view that sorts files by last modified (latest first).
    """
    media_root = settings.MEDIA_ROOT
    ck_path = settings.CKEDITOR_UPLOAD_PATH
    full_path = safe_join(media_root, ck_path)

    files = []
    path = Path(full_path)

    for file in path.glob("**/*"):
        if file.is_file():
            mime_type, _ = mimetypes.guess_type(file.name)
            if mime_type and mime_type.startswith("image/"):
                files.append({
                    'url': settings.MEDIA_URL + ck_path + '/' + file.relative_to(full_path).as_posix(),
                    'name': file.name,
                    'mtime': file.stat().st_mtime,
                })

    # Sort by most recent modification time
    files.sort(key=lambda x: x['mtime'], reverse=True)

    # Paginate (16 items per page like CKEditor default)
    paginator = Paginator(files, 16)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'ckeditor/browse_custom_admin.html', {
        'files': page_obj,
        'page_range': paginator.page_range,
        'page_obj': page_obj,
        'func_num': request.GET.get("CKEditorFuncNum"),
    })

# Delete Image
@csrf_exempt
def delete_file(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            file_name = data.get("file_name")
            print("DEBUG: Received file_name:", file_name)  # Should print e.g. uploads/2025/07/09/image.jpg

            if not file_name:
                return JsonResponse({"error": "No file name provided"}, status=400)

            file_path = safe_join(settings.MEDIA_ROOT, file_name)
            print("DEBUG: Full file_path to delete:", file_path)
            print("DEBUG: Exists?", os.path.isfile(file_path))

            if os.path.isfile(file_path):
                os.remove(file_path)
                return JsonResponse({"status": "success"})
            else:
                return JsonResponse({"error": "File not found."}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request."}, status=400)

# Upload Image
from django.core.files.storage import default_storage
from django.utils.crypto import get_random_string
@csrf_exempt
def ckeditor_upload(request):
    if request.method == 'POST' and request.FILES.get('upload'):
        upload = request.FILES['upload']
        # You may want to validate file type and size here

        # Create a unique file name to avoid collisions
        ext = os.path.splitext(upload.name)[1]
        unique_name = get_random_string(16) + ext
        upload_path = os.path.join('uploads', unique_name)

        # Save file to MEDIA_ROOT/uploads/
        saved_path = default_storage.save(upload_path, upload)

        url = settings.MEDIA_URL + saved_path
        return JsonResponse({'uploaded': True, 'url': url})

    return JsonResponse({'uploaded': False, 'error': 'Invalid upload request'})
# End


def handle_uploaded_file(request):
    if request.method == 'POST':
        upload_file = request.FILES.get('file')
        if not upload_file:
            return JsonResponse({'error': 'No file uploaded.'}, status=400)

        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        save_path = os.path.join(upload_dir, upload_file.name)

        # Check if file already exists
        if os.path.exists(save_path):
            return JsonResponse({'error': 'A file with this name already exists.'}, status=409)

        # Save the file
        with open(save_path, 'wb+') as destination:
            for chunk in upload_file.chunks():
                destination.write(chunk)

        return JsonResponse({'success': True, 'filename': upload_file.name})
    else:
        return JsonResponse({'error': 'Invalid request method.'}, status=405)
# End Browser Image

# Start code This code fetch complte image url
def make_image_urls_absolute(html_content, request):
    if not html_content:
        return ""
    soup = BeautifulSoup(html_content, "html.parser")
    for img in soup.find_all("img"):
        src = img.get("src")
        if src and src.startswith("/"):
            img["src"] = request.build_absolute_uri(src)
    return str(soup)
# End code

def home(request):
    return render(request, 'home.html')

def social_media_links(request):
    links = SocialMediaLink.objects.all()
    link_data = []

    for link in links:
        link_data.append({
            "id": link.id,
            "platform": link.platform,
            "iconclass" : link.icon_class,
            "url": link.url if hasattr(link, 'url') else None  # Add this field in your model if needed
            
        })

    response = {
        "current_time": now().strftime("%Y-%m-%d %H:%M:%S"),
        "social_media_links": link_data
    }

    return JsonResponse(response)

# Category API
# def category_list(request):
#     categories = Category.objects.filter(is_active=True)
#     data = []

#     for category in categories:
#         description_html = make_image_urls_absolute(category.description, request)

#         data.append({
#             "id": category.id,
#             "category_name": category.category_name,
#             "slug": category.slug,
#             "alt_text": category.alt_text,
#             "meta_title": category.meta_title,
#             "meta_description": category.meta_description,
#             "meta_image": request.build_absolute_uri(category.meta_image.url) if category.meta_image else None,
#             "og_title": category.og_title,
#             "og_decriptions": category.og_description,
#             "twitter_title": category.og_title,
#             "twitter_decriptions": category.og_description,
#             "meta_keywords": category.meta_keywords,
#             "canonical_url": category.canonical_url,
#             "robots_tag": category.robots_tag,
#             "publisher": category.publisher,
#             "image": request.build_absolute_uri(category.image.url) if category.image else None,
#             "short_description": category.short_description,
#             "descriptions": description_html,  # ✅ updated with absolute image URLs
#             "schema_markup": category.schema_markup,
#             "is_active": category.is_active
#         })

#     return JsonResponse(data, safe=False)
def category_list(request):
    category_slug = request.GET.get("category_slug")

    if category_slug:
        categories = Category.objects.filter(slug=category_slug, is_active=True)
    else:
        categories = Category.objects.filter(is_active=True)

    data = []

    for category in categories:
        description_html = make_image_urls_absolute(category.description, request)

        data.append({
            "id": category.id,
            "category_name": category.category_name,
            "slug": category.slug,
            "alt_text": category.alt_text,
            "meta_title": category.meta_title,
            "meta_description": category.meta_description,
            "meta_image": request.build_absolute_uri(category.meta_image.url) if category.meta_image else None,
            "og_title": category.og_title,
            "og_decriptions": category.og_description,
            "twitter_title": category.og_title,
            "twitter_decriptions": category.og_description,
            "meta_keywords": category.meta_keywords,
            "canonical_url": category.canonical_url,
            "robots_tag": category.robots_tag,
            "publisher": category.publisher,
            "image": request.build_absolute_uri(category.image.url) if category.image else None,
            "short_description": category.short_description,
            "descriptions": description_html,  # ✅ updated with absolute image URLs
            "schema_markup": category.schema_markup,
            "is_active": category.is_active
        })

    return JsonResponse(data, safe=False)
# End Category API

# Product API

# def make_image_urls_absolute(html_content, request):
#     if not html_content:
#         return ""
#     soup = BeautifulSoup(html_content, "html.parser")
#     for img in soup.find_all("img"):
#         src = img.get("src")
#         if src and src.startswith("/"):
#             img["src"] = request.build_absolute_uri(src)
#     return str(soup)


@require_GET
def product_list_api(request):
    category_name = request.GET.get('category')
    slug = request.GET.get('slug')
    limit = request.GET.get('limit')

    products = Product.objects.all()

    if slug:
        products = products.filter(slug=slug)

    if category_name:
        products = products.filter(category__category_name__iexact=category_name)

    if limit:
        try:
            limit = int(limit)
            products = products[:limit]
        except ValueError:
            pass  # Ignore invalid limit values

    data = []
    for product in products:
        image_url = request.build_absolute_uri(product.image.url) if product.image else None
        description = make_image_urls_absolute(product.description, request)

        attributes = [
            {"title": attr.title, "value": attr.value}
            for attr in product.attributes.all()
        ]

        gallery = [
            {
                "image": request.build_absolute_uri(img.image.url),
                "alt_text": img.alt_text
            }
            for img in product.gallery_images.all()
        ]

        data.append({
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "image": image_url,
            "alt_text": product.alt_text,
            "category": product.category.category_name,
            "descriptions": description,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_image": request.build_absolute_uri(product.meta_image.url) if product.meta_image else None,
            "og_title": product.og_title,
            "og_decriptions": product.og_description,
            "twitter_title": product.og_title,
            "twitter_decriptions": product.og_description,
            "meta_keywords": product.meta_keywords,
            "canonical_url": product.canonical_url,
            "robots_tag": product.robots_tag,
            "publisher": product.publisher,
            "attributes": attributes,
            "gallery_images": gallery,
            "schema_markup" : product.schema_markup,
            "updated_at": product.updated_at.strftime("%Y-%m-%d %H:%M:%S") if product.updated_at else None,  # ✅ Add this line
        })

    return JsonResponse(data, safe=False)



def testimonial_list(request):
    testimonials = Testimonial.objects.all()
    testimonial_data = []

    for t in testimonials:
        image_url = request.build_absolute_uri(t.profile_image.url) if t.profile_image else None
        testimonial_data.append({
            "id": t.id,
            "name": t.name,
            "verified": t.verified,
            "profile_image": image_url,
            "rating": t.rating,
            "title": t.title,
            "testimonial": t.testimonial
        })

    response = {
        # "current_time": now().strftime("%Y-%m-%d %H:%M:%S"),
        "testimonials": testimonial_data
    }

    return JsonResponse(response)


def banner_api(request):
    banners = Banner.objects.all()
    data = []

    for banner in banners:
        image_url = request.build_absolute_uri(banner.image.url) if banner.image else None

        data.append({
            "id": banner.id,
            "title": banner.title,
            "subtitle": banner.subtitle,
            "image": image_url,
            "alt_text" : banner.alt_text,
            "enquiry_button_text": banner.enquiry_button_text,
        })

    return JsonResponse(data, safe=False)

# Start Blog 
def blog_list(request):
    blogs = Blog.objects.all()
    blog_data = []

    for blog in blogs:
        print(blog.updated_at) 
        image_url = request.build_absolute_uri(blog.image.url) if blog.image else None

         # Process content to convert <img src="/media/..."> to full URLs
        soup = BeautifulSoup(blog.content, 'html.parser')
        for img in soup.find_all('img'):
            src = img.get('src')
            if src and src.startswith('/'):
                img['src'] = request.build_absolute_uri(src)

        blog_data.append({
            "id": blog.id,
            "title": blog.title,
            "slug": blog.slug,
            "description": blog.description,
            "content": str(soup),
            "image": image_url,
            "alt_text" : blog.alt_text,
            "meta_title": blog.meta_title,
            "meta_description": blog.meta_description,
            "meta_image": request.build_absolute_uri(blog.meta_image.url) if blog.meta_image else None,  # ✅ added
            "og_title": blog.og_title,
            "og_decriptions": blog.og_description,
            "twitter_title": blog.og_title,
            "twitter_decriptions": blog.og_description,
            "meta_keywords": blog.meta_keywords,
            "canonical_url": blog.canonical_url,
            "robots_tag": blog.robots_tag,
            "publisher" : blog.publisher,
            "schema_markup" : blog.schema_markup,
            "date_posted": blog.date_posted.strftime("%Y-%m-%d %H:%M:%S") if blog.date_posted else None,
            "updated_at": blog.updated_at.strftime("%Y-%m-%d %H:%M:%S") if blog.updated_at else None,
        })

    response = {
        "blogs": blog_data
    }

    return JsonResponse(response)


@api_view(['GET', 'POST'])
@csrf_exempt
def blog_comments(request):
    if request.method == 'GET':
        blog_id = request.GET.get('blog_id')
        if blog_id:
            try:
                blog_id = int(blog_id)
                comments = Comment.objects.filter(blog_id=blog_id, is_active=True).values()
            except ValueError:
                return JsonResponse({"error": "Invalid blog_id"}, status=400)
        else:
            comments = Comment.objects.filter(is_active=True).values()
        return JsonResponse(list(comments), safe=False)

    elif request.method == 'POST':
        try:
            # For application/json
            if request.content_type == "application/json":
                data = json.loads(request.body)
                blog_id = data.get('blog_id')
                name = data.get('name')
                email = data.get('email')
                comment_text = data.get('comment')

            # For form-data or x-www-form-urlencoded
            else:
                blog_id = request.POST.get('blog_id')
                name = request.POST.get('name')
                email = request.POST.get('email')
                comment_text = request.POST.get('comment')

            if not all([blog_id, name, email, comment_text]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            comment = Comment.objects.create(
                blog_id=blog_id,
                name=name,
                email=email,
                comment=comment_text,
                created_at=timezone.now()
            )

            return JsonResponse({"success": True, "comment_id": comment.id}, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        
# End Blog


# Start About Page Get APi
@api_view(['GET'])
def get_about_us(request):
    try:
        about = AboutUs.objects.first()
        serializer = AboutUsSerializer(about, context={'request': request})
        return Response(serializer.data)
    except:
        return Response({"error": "About Us content not found."}, status=404)
    
# End About Page


# Start Product Catalogues
@api_view(['GET'])
def product_catalogue_list(request):
    catalogues = ProductCatalogue.objects.all()
    serializer = ProductCatalogueSerializer(catalogues, many=True, context={'request': request})
    return Response(serializer.data)

# End Product Catalogues

# Start Home Page Content
def get_homepage_content(request):
    try:
        homepage = HomePageContent.objects.latest('updated_at')
        data = {
            "title": homepage.title,
            "content": homepage.content,
            "meta_title": homepage.meta_title,
            "meta_description": homepage.meta_description,
            "meta_image": request.build_absolute_uri(homepage.meta_image.url) if homepage.meta_image else None,
            "og_title": homepage.og_title,
            "og_description": homepage.og_description,
            "twitter_title": homepage.twitter_title,
            "twitter_description": homepage.twitter_description,
            "meta_keywords": homepage.meta_keywords,
            "canonical_url": homepage.canonical_url,
            "robots_tag": homepage.robots_tag,
            "publisher": homepage.publisher,
            "schema_markup": homepage.schema_markup,

            "main_heading": homepage.main_heading,
            "description_paragraph": homepage.description_paragraph,

            "icons": [
                {
                    "image": request.build_absolute_uri(homepage.icon1_image.url) if homepage.icon1_image else None,
                    "alt": homepage.icon1_alt,
                    "heading": homepage.icon1_heading,
                    "subtext": homepage.icon1_subtext,
                },
                {
                    "image": request.build_absolute_uri(homepage.icon2_image.url) if homepage.icon2_image else None,
                    "alt": homepage.icon2_alt,
                    "heading": homepage.icon2_heading,
                    "subtext": homepage.icon2_subtext,
                },
                {
                    "image": request.build_absolute_uri(homepage.icon3_image.url) if homepage.icon3_image else None,
                    "alt": homepage.icon3_alt,
                    "heading": homepage.icon3_heading,
                    "subtext": homepage.icon3_subtext,
                },
                {
                    "image": request.build_absolute_uri(homepage.icon4_image.url) if homepage.icon4_image else None,
                    "alt": homepage.icon4_alt,
                    "heading": homepage.icon4_heading,
                    "subtext": homepage.icon4_subtext,
                },
            ],

            # ✅ About Section block
            "about_section": {
                "subtitle": homepage.subtitle,
                "description": homepage.about_description,
                "image": request.build_absolute_uri(homepage.about_image.url) if homepage.about_image else None,
                "image_alt_text": homepage.about_image_alt_text,
                "video_url": homepage.video_url,
            },

            "updated_at": homepage.updated_at,
        }
        return JsonResponse(data)
    except HomePageContent.DoesNotExist:
        return JsonResponse({"error": "Homepage content not found."}, status=404)
    

# Start Enquiry Form GET/POST API

@csrf_exempt
@require_http_methods(["GET", "POST"])
def post_enquiry_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            product_name = data.get('product_name')
            name = data.get('name')
            email = data.get('email')
            phone_number = data.get('phone_number')
            message = data.get('message')

            # Basic validation
            if not all([product_name, name, email, phone_number, message]):
                return JsonResponse({'error': 'All fields are required.'}, status=400)

            # Save enquiry
            Enquiry.objects.create(
                product_name=product_name,
                name=name,
                email=email,
                phone_number=phone_number,
                message=message
            )

            return JsonResponse({'message': 'Enquiry submitted successfully.'}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON.'}, status=400)

    elif request.method == 'GET':
        enquiries = Enquiry.objects.all().order_by('-created_at')
        data = []
        for enquiry in enquiries:
            data.append({
                'id': enquiry.id,
                'product_name': enquiry.product_name,
                'name': enquiry.name,
                'email': enquiry.email,
                'phone_number': enquiry.phone_number,
                'message': enquiry.message,
                'created_at': enquiry.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            })
        return JsonResponse(data, safe=False)
    

# Conatct Details
class ContactDetailView(generics.ListAPIView):
    queryset = ContactDetail.objects.all()
    serializer_class = ContactDetailSerializer

    
# End

# Conatct form Message
class ContactMessageView(APIView):
    def post(self, request):
        serializer = ContactMessageSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Message received successfully.'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
# End

# Start Product Reviews api
@api_view(['GET', 'POST'])
@csrf_exempt
def reviews_list(request):
    """
    GET /api/reviews/?product_id=3
    - Returns a list of reviews.
    - If product_id is provided, filters reviews by product.

    POST /api/reviews/
    - Creates a new review.
    - Required fields: product_id, user_name, email, rating, comment
    """
    if request.method == 'GET':
        product_id = request.GET.get('product_id')

        if product_id:
            try:
                product_id = int(product_id)
                reviews = ProductReview.objects.filter(product_id=product_id).values()
            except ValueError:
                return JsonResponse({"error": "Invalid product_id"}, status=400)
        else:
            reviews = ProductReview.objects.all().values()

        return JsonResponse(list(reviews), safe=False)

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            name = data.get('name')
            email = data.get('email')
            rating = data.get('rating')
            comment = data.get('comment')

            # Basic validation
            if not all([product_id, name, email, rating, comment]):
                return JsonResponse({"error": "Missing required fields"}, status=400)

            review = ProductReview.objects.create(
                product_id=product_id,
                name=name,
                email = email,
                rating=rating,
                comment=comment,
                created_at=timezone.now()
            )

            return JsonResponse({"success": True, "review_id": review.id}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        
# End

class LegalPageDetailView(APIView):
    def get(self, request, page_type):
        try:
            page = LegalstaticPage.objects.get(page_type=page_type)
            serializer = LegalPageSerializer(page)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except LegalstaticPage.DoesNotExist:
            return Response({"error": "Page not found."}, status=status.HTTP_404_NOT_FOUND)
        

def product_catalogue_api(request):
    catalogues = ProductCatalogue.objects.all()
    data = []

    for catalogue in catalogues:
        thumbnail_url = request.build_absolute_uri(catalogue.thumbnail.url) if catalogue.thumbnail else None
        pdf_url = request.build_absolute_uri(catalogue.pdf_file.url) if catalogue.pdf_file else None

        data.append({
            "id": catalogue.id,
            "name": catalogue.name,
            "thumbnail": thumbnail_url,
            "pdf_file": pdf_url,
        })

    return JsonResponse(data, safe=False)



class PageMetaAPIView(APIView):
    def get(self, request):
        page = request.GET.get('page')
        if page:
            try:
                meta = PageMeta.objects.get(page=page)
                serializer = PageMetaSerializer(meta)
                return Response(serializer.data)
            except PageMeta.DoesNotExist:
                return Response({'error': 'Page meta not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Return list of available pages for dropdown
            return Response({
                'available_pages': dict(PageMeta.PAGE_CHOICES)
            })
        
# Home page Content 
class HomePageContentAPIView(APIView):
    def get(self, request, *args, **kwargs):
        try:
            homepage_content = HomePageContent.objects.latest('updated_at')  # fetch latest entry
            serializer = HomePageContentSerializer(homepage_content, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except HomePageContent.DoesNotExist:
            return Response({"detail": "HomePage content not found."}, status=status.HTTP_404_NOT_FOUND)
        
# End

# Subscribe

@csrf_exempt  # For simplicity, exempt CSRF (better to use csrf token in production)
def subscribe_api(request):
    # if request.method == "GET":
    #     return JsonResponse({"message": "API is working, send POST to subscribe"})
    if request.method == "GET":
        subscribers = Subscriber.objects.all().values('id', 'email')
        return JsonResponse({"subscribers": list(subscribers)}, safe=False)
    
    elif request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get('email')
            if not email:
                return JsonResponse({"error": "Email is required"}, status=400)
            
            subscriber, created = Subscriber.objects.get_or_create(email=email)
            if created:
                return JsonResponse({"message": "Successfully subscribed"}, status=201)
            else:
                return JsonResponse({"message": "Email already subscribed"}, status=200)
        
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    else:
        return JsonResponse({"error": "Invalid request method"}, status=405)

# end


class BlogCategoryList(APIView):
    def get(self, request):
        categories = BlogCategory.objects.all()
        serializer = BlogCategorySerializer(categories, many=True)
        return Response(serializer.data)

class BlogTagList(APIView):
    def get(self, request):
        tags = BlogTag.objects.all()
        serializer = BlogTagSerializer(tags, many=True)
        return Response(serializer.data)