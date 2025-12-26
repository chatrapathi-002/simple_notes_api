from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from api.models import Tags, Notes


class TagTests(APITestCase):
    def setUp(self):
        """Set up test data"""
        self.tags_list_url = reverse('tags')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )

        # Get authentication token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    def test_create_tag(self):
        """Test creating a new tag"""
        tag_data = {'name': 'work'}
        response = self.client.post(self.tags_list_url, tag_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'work')
        self.assertEqual(Tags.objects.count(), 1)
        self.assertEqual(Tags.objects.first().user, self.user)

    def test_create_duplicate_tag_same_user(self):
        """Test creating duplicate tag for same user fails"""
        # Create first tag
        Tags.objects.create(name='work', user=self.user)

        # Try to create duplicate
        tag_data = {'name': 'work'}
        response = self.client.post(self.tags_list_url, tag_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_same_tag_different_user(self):
        """Test different users can have tags with same name"""
        # Create tag for first user
        Tags.objects.create(name='work', user=self.user)

        # Switch to other user
        refresh = RefreshToken.for_user(self.other_user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

        # Create same tag name for different user
        tag_data = {'name': 'work'}
        response = self.client.post(self.tags_list_url, tag_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Tags.objects.count(), 2)

    def test_list_tags(self):
        """Test listing user's tags"""
        # Create tags for both users
        Tags.objects.create(name='work', user=self.user)
        Tags.objects.create(name='personal', user=self.user)
        Tags.objects.create(name='other', user=self.other_user)

        response = self.client.get(self.tags_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Only user's tags
        tag_names = [tag['name'] for tag in response.data]
        self.assertIn('work', tag_names)
        self.assertIn('personal', tag_names)
        self.assertNotIn('other', tag_names)

    def test_retrieve_tag(self):
        """Test retrieving a specific tag"""
        tag = Tags.objects.create(name='work', user=self.user)
        url = reverse('tag-details', kwargs={'pk': tag.id})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'work')

    def test_retrieve_other_user_tag(self):
        """Test user cannot retrieve another user's tag"""
        other_tag = Tags.objects.create(name='other', user=self.other_user)
        url = reverse('tag-details', kwargs={'pk': other_tag.id})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_tag(self):
        """Test updating a tag"""
        tag = Tags.objects.create(name='work', user=self.user)
        url = reverse('tag-details', kwargs={'pk': tag.id})

        update_data = {'name': 'updated-work'}
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'updated-work')

        tag.refresh_from_db()
        self.assertEqual(tag.name, 'updated-work')

    def test_delete_tag(self):
        """Test deleting a tag"""
        tag = Tags.objects.create(name='work', user=self.user)
        url = reverse('tag-details', kwargs={'pk': tag.id})

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Tags.objects.count(), 0)

    def test_unauthenticated_access(self):
        """Test unauthenticated users cannot access tags"""
        self.client.credentials()  # Remove authentication
        response = self.client.get(self.tags_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class NoteTests(APITestCase):
    def setUp(self):
        """Set up test data"""
        self.notes_list_url = reverse('notes')
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )

        # Create tags
        self.tag = Tags.objects.create(name='work', user=self.user)
        self.other_tag = Tags.objects.create(name='personal', user=self.other_user)

        # Get authentication token
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    def test_create_note_without_tag(self):
        """Test creating a note without a tag"""
        note_data = {
            'title': 'Test Note',
            'content': 'This is a test note'
        }
        response = self.client.post(self.notes_list_url, note_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Test Note')
        self.assertEqual(response.data['content'], 'This is a test note')
        self.assertIsNone(response.data['tags'])

    def test_create_note_with_tag(self):
        """Test creating a note with a tag"""
        note_data = {
            'title': 'Work Note',
            'content': 'Meeting notes',
            'tag_id': self.tag.id
        }
        response = self.client.post(self.notes_list_url, note_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Work Note')
        self.assertEqual(response.data['tags']['name'], 'work')

    def test_create_note_with_invalid_tag(self):
        """Test creating note with another user's tag fails"""
        note_data = {
            'title': 'Invalid Note',
            'content': 'This should fail',
            'tag_id': self.other_tag.id  # Other user's tag
        }
        response = self.client.post(self.notes_list_url, note_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_notes(self):
        """Test listing user's notes"""
        # Create notes for both users
        Notes.objects.create(title='User Note 1', content='Content 1', user=self.user, tags=self.tag)
        Notes.objects.create(title='User Note 2', content='Content 2', user=self.user)
        Notes.objects.create(title='Other Note', content='Other content', user=self.other_user)

        response = self.client.get(self.notes_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Only user's notes

    def test_retrieve_note(self):
        """Test retrieving a specific note"""
        note = Notes.objects.create(title='Test Note', content='Test content', user=self.user, tags=self.tag)
        url = reverse('note-details', kwargs={'pk': note.id})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Note')
        self.assertEqual(response.data['tags']['name'], 'work')

    def test_retrieve_other_user_note(self):
        """Test user cannot retrieve another user's note"""
        other_note = Notes.objects.create(title='Other Note', user=self.other_user)
        url = reverse('note-details', kwargs={'pk': other_note.id})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_note(self):
        """Test updating a note"""
        note = Notes.objects.create(title='Original', content='Original content', user=self.user)
        url = reverse('note-details', kwargs={'pk': note.id})

        update_data = {
            'title': 'Updated Title',
            'content': 'Updated content',
            'tag_id': self.tag.id
        }
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated Title')
        self.assertEqual(response.data['tags']['name'], 'work')

    def test_partial_update_note(self):
        """Test partial update of a note"""
        note = Notes.objects.create(title='Original', content='Original content', user=self.user)
        url = reverse('note-details', kwargs={'pk': note.id})

        update_data = {'title': 'Partially Updated'}
        response = self.client.patch(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Partially Updated')
        self.assertEqual(response.data['content'], 'Original content')  # Unchanged

    def test_delete_note(self):
        """Test deleting a note"""
        note = Notes.objects.create(title='To Delete', user=self.user)
        url = reverse('note-details', kwargs={'pk': note.id})

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Notes.objects.count(), 0)

    def test_note_creation_requires_authentication(self):
        """Test note creation requires authentication"""
        self.client.credentials()  # Remove authentication
        note_data = {'title': 'Test', 'content': 'Test'}
        response = self.client.post(self.notes_list_url, note_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_tag_str_method(self):
        """Test Tag model string representation"""
        tag = Tags.objects.create(name='test-tag', user=self.user)
        self.assertEqual(str(tag), 'test-tag')

    def test_note_str_method(self):
        """Test Note model string representation"""
        note = Notes.objects.create(title='Test Note', user=self.user)
        self.assertEqual(str(note), 'Test Note')

    def test_unique_together_tag_name_user(self):
        """Test that tag name must be unique per user"""
        Tags.objects.create(name='duplicate', user=self.user)
        with self.assertRaises(Exception):  # Should raise IntegrityError
            Tags.objects.create(name='duplicate', user=self.user)

    def test_different_users_can_have_same_tag_name(self):
        """Test that different users can have tags with same name"""
        user2 = User.objects.create_user(username='user2', password='pass')
        Tags.objects.create(name='same', user=self.user)
        Tags.objects.create(name='same', user=user2)  # Should not raise error
        self.assertEqual(Tags.objects.filter(name='same').count(), 2)
