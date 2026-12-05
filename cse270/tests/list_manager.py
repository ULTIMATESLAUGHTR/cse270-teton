my_list = []

def initialize_list():
    my_list.clear()

def get_list():
    return my_list

def add_to_list(item):
    my_list.append(item)

def remove_from_list(item):
    my_list.remove(item)

def replace_item_in_list(item, replacement):
    index = my_list.index(item)
    my_list[index] = replacement

def get_item_at_position(position):
    if position < 1 or position > len(my_list):
        raise ValueError("Position is outside the list")
    return my_list[position - 1]