from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskTests(TestCase):
    def test_task_is_created(self):
        response = self.client.post(reverse('todo:task_create'), {
            'title': 'Test task',
            'description': 'Test description',
        })
        self.assertRedirects(response, reverse('todo:task_list'))
        self.assertTrue(Task.objects.filter(title='Test task').exists())

    def test_task_title_is_required(self):
        response = self.client.post(reverse('todo:task_create'), {
            'title': ' ',
            'description': 'Description',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This field is required.')
        self.assertFalse(Task.objects.exists())

    def test_task_can_be_updated(self):
        task = Task.objects.create(title='Old', description='Old')
        response = self.client.post(reverse('todo:task_update', args=[task.pk]), {
            'title': 'New',
            'description': 'Updated',
            'completed': 'on',
        })
        self.assertRedirects(response, reverse('todo:task_list'))
        task.refresh_from_db()
        self.assertEqual(task.title, 'New')
        self.assertTrue(task.completed)

    def test_task_can_be_toggled_and_deleted(self):
        task = Task.objects.create(title='Toggle')
        response = self.client.post(reverse('todo:task_toggle_complete', args=[task.pk]))
        self.assertRedirects(response, reverse('todo:task_list'))
        task.refresh_from_db()
        self.assertTrue(task.completed)

        response = self.client.post(reverse('todo:task_delete', args=[task.pk]))
        self.assertRedirects(response, reverse('todo:task_list'))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())
