# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),
        ('tasks', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserActivityLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('action', models.CharField(choices=[('task_created', 'Task Created'), ('task_updated', 'Task Updated'), ('task_deleted', 'Task Deleted'), ('task_toggled', 'Task Toggled'), ('category_created', 'Category Created'), ('category_deleted', 'Category Deleted'), ('user_registered', 'User Registered'), ('user_login', 'User Login'), ('user_logout', 'User Logout'), ('password_reset', 'Password Reset'), ('export_csv', 'CSV Export'), ('export_pdf', 'PDF Export')], max_length=20)),
                ('description', models.TextField(blank=True)),
                ('ip_address', models.GenericIPAddressField(blank=True, null=True)),
                ('user_agent', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='activity_logs', to='users.user')),
            ],
            options={
                'ordering': ('-created_at',),
            },
        ),
    ]
