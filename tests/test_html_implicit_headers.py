import pytest

from tablib import Dataset


@pytest.mark.parametrize(
    ('markup', 'headers', 'rows'),
    [
        ('<tr><th>Name</th></tr><tr><td>Alice</td></tr>',
         ['Name'], [('Alice',)]),
        (('<tbody><tr><th>Name</th><th>Age</th></tr>'
          '<tr><td>Alice</td><td>20</td></tr></tbody>'),
         ['Name', 'Age'], [('Alice', '20')]),
        (('<thead><tr><th>Name</th></tr></thead>'
          '<tbody><tr><th>Alice</th></tr></tbody>'),
         ['Name'], [('Alice',)]),
        ('<tr><th scope="row">Alice</th><td>20</td></tr>',
         None, [('Alice', '20')]),
        ('<tr><th scope="row">Alice</th></tr>',
         None, [('Alice',)]),
        (('<tr><th role="rowheader">Alice</th></tr>'
          '<tr><th role="rowheader">Bob</th></tr>'),
         None, [('Alice',), ('Bob',)]),
        ('<tr><th role="columnheader">Name</th></tr>', ['Name'], []),
        ('<tr><td>Alice</td></tr><tr><th>Bob</th></tr>',
         None, [('Alice',), ('Bob',)]),
        ('<tr><th scope="col">Name</th></tr>', ['Name'], []),
    ],
)
def test_html_implicit_column_headers(markup, headers, rows):
    data = Dataset().load(f'<table>{markup}</table>', format='html')
    assert data.headers == headers
    assert list(data) == rows
