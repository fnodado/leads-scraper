from botasaurus_server.server import Server
from botasaurus_server.filters import (
    IsNotNullCheckbox,
    MinNumberInput,
    SearchTextInput,
)
from botasaurus_server.sorts import (
    AlphabeticAscendingSort,
    AlphabeticDescendingSort,
    NumericAscendingSort,
    NumericDescendingSort,
)
from botasaurus_server.views import Field, View

from src.scrape_heading_task import scrape_leads


def _task_name(data):
    keyword  = (data.get('keyword')  or '').strip()
    location = (data.get('location') or '').strip()
    return f'{keyword} in {location}' if keyword and location else 'Leads Scrape'


# Field names must be all-lowercase so generated sort IDs (e.g.
# "rating_numeric_descending_sort") survive botasaurus_server's
# validate_sort() call that does sort.lower() before comparing.
Server.add_scraper(
    scrape_leads,
    display_name='Google Maps Leads Scraper',
    get_task_name=_task_name,
    filters=[
        SearchTextInput('name'),
        SearchTextInput('location'),
        SearchTextInput('keyword'),
        IsNotNullCheckbox('email'),
        IsNotNullCheckbox('phone'),
        MinNumberInput('rating'),
        MinNumberInput('reviews'),
    ],
    sorts=[
        AlphabeticAscendingSort('name'),
        AlphabeticDescendingSort('name'),
        NumericDescendingSort('rating', is_default=True),
        NumericAscendingSort('rating'),
        NumericDescendingSort('reviews'),
        NumericAscendingSort('reviews'),
    ],
    views=[
        View('All Fields', [
            Field('name',     output_key='Name'),
            Field('phone',    output_key='Phone'),
            Field('email',    output_key='Email'),
            Field('website',  output_key='Website'),
            Field('address',  output_key='Address'),
            Field('rating',   output_key='Rating'),
            Field('reviews',  output_key='Reviews'),
            Field('keyword',  output_key='Keyword'),
            Field('location', output_key='Location'),
        ]),
        View('Contact Info', [
            Field('name',    output_key='Name'),
            Field('phone',   output_key='Phone'),
            Field('email',   output_key='Email'),
            Field('website', output_key='Website'),
            Field('rating',  output_key='Rating'),
            Field('reviews', output_key='Reviews'),
        ]),
    ],
)
