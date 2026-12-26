#!/usr/bin/env python3
from django.conf import settings
from django.core.management import execute_from_command_line
from django.core.management.utils import get_random_secret_key
from django.http import HttpResponse
from django.urls import path


def hello_world(request):
	return HttpResponse('Hello World!', content_type='text/plain')


def main():
	settings.configure(
		SECRET_KEY=get_random_secret_key(),
		ALLOWED_HOSTS=['localhost', '127.0.0.1', '[::1]'],
		ROOT_URLCONF=(path('helloworld', hello_world),),
	)
	execute_from_command_line()


if __name__ == '__main__':
	main()
