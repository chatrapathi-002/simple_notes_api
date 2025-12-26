from django.urls import path
from api.views import TagDetailView, TagListCreateView, NoteDetailView, NoteListCreateView

urlpatterns = [
    path('tags/', TagListCreateView.as_view(), name='tags'),
    path('tags/<int:pk>/', TagDetailView.as_view(), name='tag-details'),
    path('notes/', NoteListCreateView.as_view(), name='notes'),
    path('notes/<int:pk>/', NoteDetailView.as_view(), name='note-details'),
    
]