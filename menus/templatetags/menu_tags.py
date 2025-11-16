from django import template
from django.urls import reverse, NoReverseMatch
from ..models import Menu, MenuItem
from django.db import connection

register = template.Library()


@register.inclusion_tag('menus/menu.html', takes_context=True)
def draw_menu(context, menu_name):
    request = context['request']
    items = list(
        MenuItem.objects
        .filter(menu__name=menu_name)
        .select_related('parent', 'menu')
        .order_by('order')
    )
    item_map = {item.id: item for item in items}

    children_map = {item.id: [] for item in items}
    roots = []

    for item in items:
        if item.parent_id and item.parent_id in item_map:
            children_map[item.parent_id].append(item)
        else:
            roots.append(item)

    for child_list in children_map.values():
        child_list.sort(key=lambda x: x.order)

    current_url = request.path
    active_item = None
    for item in items:
        item_url = get_item_url(item)
        if item_url == current_url:
            active_item = item
            break

    path_active = set()

    if active_item:
        current = active_item
        while current:
            path_active.add(current.id)
            current = current.parent

    return {
        'roots': roots,
        'children_map': children_map,
        'path_active': path_active,
        'active_id': active_item.id if active_item else None,
        'get_item_url': get_item_url,
    }


def get_item_url(item):
    if ':' in item.url:
        try:
            return reverse(item.url)
        except NoReverseMatch:
            return '#'
    return item.url


@register.filter
def item_url(item):
    return get_item_url(item)

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)