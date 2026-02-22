from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)          # "Noutbuklar", "Aksessuarlar"
    slug = models.SlugField(unique=True)              # URL uchun: /category/noutbuklar/
    icon = models.CharField(max_length=10, blank=True) # Emoji: 💻

    class Meta:
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)            # "Lenovo IdeaPad 3"
    slug = models.SlugField(unique=True)
    image = models.ImageField(upload_to='products/')   # Mahsulot rasmi
    description = models.TextField(blank=True)
    specs = models.CharField(max_length=300)           # "Intel i5 / 8GB RAM / 256GB SSD"
    price = models.DecimalField(max_digits=12, decimal_places=0)      # 5200000
    old_price = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    is_new = models.BooleanField(default=False)
    in_stock = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def discount_percent(self):
        """Chegirma foizini hisoblash"""
        if self.old_price and self.old_price > self.price:
            return round((1 - self.price / self.old_price) * 100)
        return 0


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Yangi'),
        ('confirmed', 'Tasdiqlangan'),
        ('delivered', 'Yetkazildi'),
        ('cancelled', 'Bekor qilingan'),
    ]

    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    total_price = models.DecimalField(max_digits=12, decimal_places=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Buyurtma #{self.id} — {self.full_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=12, decimal_places=0)  # Sotib olingan narx

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
