# # app/management/commands/populate_products.py
# import os
# import random
# from django.core.management.base import BaseCommand # type: ignore
# from django.conf import settings # type: ignore
# from app.models import Product, Brand, Category

# class Command(BaseCommand):
#     help = 'Populates the database with sample products'
    
#     def handle(self, *args, **options):
#         brands = ['Toyota', 'Honda', 'Ford', 'BMW', 'Mercedes', 'Audi']
#         categories = ['Sedan', 'SUV', 'Hatchback', 'Coupe', 'Convertible']
#         colors = ['Red', 'Blue', 'Black', 'White', 'Silver', 'Gray']
#         models = ['Model X', 'Model S', 'Classic', 'Premium', 'Deluxe', 'Sport']
        
#         # Create brands and categories
#         for brand in brands:
#             Brand.objects.get_or_create(name=brand)
            
#         for category in categories:
#             Category.objects.get_or_create(name=category)
        
#         # Create 120 products
#         for i in range(120):
#             brand = Brand.objects.order_by('?').first()
#             category = Category.objects.order_by('?').first()
            
#             Product.objects.create(
#                 name=f"{random.choice(colors)} {brand.name} {random.choice(models)}",
#                 brand=brand,
#                 category=category,
#                 price=random.randint(500000, 5000000),
#                 description=f"Premium {random.choice(colors)} vehicle with excellent features",
#                 image=f"vehicle_images/{(i % 12) + 1}.jpg"
#             )
        
#         self.stdout.write(self.style.SUCCESS('Successfully created 120 sample products'))