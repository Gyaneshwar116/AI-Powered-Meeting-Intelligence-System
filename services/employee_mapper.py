

def employee_mappers(action_items,employees):

    employee_lookup = {
        employee['name'].lower():employee for employee in employees
    }

    for item in action_items:

        owner = item['owner']

        if owner :

            employee = employee_lookup.get(owner.lower())

            if employee:
                item["owner_email"] = employee["email"]
                item["owner_role"] = employee["role"]

            else:
                item["owner_email"] = None
                item["owner_role"] = None

        else:
            item["owner_email"] = None
            item["owner_role"] = None

    return action_items