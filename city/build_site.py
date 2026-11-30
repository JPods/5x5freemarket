#!/usr/bin/env python3
"""Build the city page: python3 build_site.py

One page, index.html: the questionnaire for a US city and the prompt it writes.
Edit site.json (the words and the prompt) and data-sources.json (the questions, the data
sources, the fund settings), then run this. Never edit index.html by hand.

The page is built by the same code as the country questionnaire, in ../country/build_site.py.
style.css and questionnaire.js here are copies made by this build; edit the ones in ../country.
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
COUNTRY = os.path.join(HERE, '..', 'country')
sys.path.insert(0, COUNTRY)
import build_site as country

country.HERE = HERE   # read and write in this folder
for name in ('style.css', 'questionnaire.js'):
    shutil.copyfile(os.path.join(COUNTRY, name), os.path.join(HERE, name))
site = json.loads(country.read('site.json'))
data = json.loads(country.read('data-sources.json'))
country.write('index.html', country.questionnaire(site, data))
