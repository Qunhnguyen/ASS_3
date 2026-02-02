from django.db import models


class Language(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    code = models.CharField(db_column='Code', max_length=255, null=True, blank=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'language'


class Publisher(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    email = models.CharField(db_column='Email', max_length=255, null=True, blank=True)
    phone = models.CharField(db_column='Phone', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'publisher'


class Category(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)
    slug = models.CharField(db_column='Slug', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'category'


class Tag(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'tag'


class Author(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    full_name = models.CharField(db_column='FullName', max_length=255, null=True, blank=True)
    bio = models.CharField(db_column='Bio', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'author'


class Book(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    language = models.ForeignKey('catalog.Language', db_column='LanguageID', on_delete=models.DO_NOTHING, related_name='books')
    publisher = models.ForeignKey('catalog.Publisher', db_column='PublisherID', on_delete=models.DO_NOTHING, related_name='books')
    category = models.ForeignKey('catalog.Category', db_column='CategoryID', on_delete=models.DO_NOTHING, related_name='books')
    title = models.CharField(db_column='Title', max_length=255, null=True, blank=True)
    price = models.DecimalField(db_column='Price', max_digits=19, decimal_places=0, null=True, blank=True)
    description = models.CharField(db_column='Description', max_length=255, null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'book'


class BookFormat(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    name = models.CharField(db_column='Name', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'bookformat'


class BookEdition(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book_format = models.ForeignKey('catalog.BookFormat', db_column='BookFormatID', on_delete=models.DO_NOTHING, related_name='editions')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='editions')
    isbn = models.CharField(db_column='Isbn', max_length=255, null=True, blank=True)
    pages = models.IntegerField(db_column='Pages')
    publish_date = models.IntegerField(db_column='PublishDate', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'bookedition'


class BookImage(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='images')
    url = models.CharField(db_column='Url', max_length=255, null=True, blank=True)
    is_cover = models.BooleanField(db_column='IsCover', default=False)
    sort_order = models.IntegerField(db_column='SortOrder')

    class Meta:
        managed = False
        db_table = 'bookimage'


class BookAuthor(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    author = models.ForeignKey('catalog.Author', db_column='AuthorID', on_delete=models.DO_NOTHING, related_name='book_authors')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='book_authors')
    role = models.CharField(db_column='Role', max_length=255, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'bookauthor'


class BookTag(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    tag = models.ForeignKey('catalog.Tag', db_column='TagID', on_delete=models.DO_NOTHING, related_name='book_tags')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='book_tags')

    class Meta:
        managed = False
        db_table = 'booktag'


class Rating(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='ratings')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='ratings')
    stars = models.IntegerField(db_column='Stars')
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'rating'


class Review(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='reviews')
    book = models.ForeignKey('catalog.Book', db_column='BookID', on_delete=models.DO_NOTHING, related_name='reviews')
    content = models.CharField(db_column='Content', max_length=255, null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)
    status = models.IntegerField(db_column='Status', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'review'


class SearchHistory(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)
    user = models.ForeignKey('accounts.User', db_column='UserID', on_delete=models.DO_NOTHING, related_name='search_histories')
    filters_json = models.IntegerField(db_column='FiltersJson', null=True, blank=True)
    keyword = models.CharField(db_column='Keyword', max_length=255, null=True, blank=True)
    created_at = models.IntegerField(db_column='CreatedAt', null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'searchhistory'


Book.add_to_class(
    'authors',
    models.ManyToManyField('catalog.Author', through='catalog.BookAuthor', related_name='books')
)
Book.add_to_class(
    'tags',
    models.ManyToManyField('catalog.Tag', through='catalog.BookTag', related_name='books')
)
