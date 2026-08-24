#!/usr/bin/python3
import datetime
import re
import sys
import requests
import locale
import json

locale.setlocale(locale.LC_TIME, 'nb_NO.UTF-8')

menu_dict = {}
today = datetime.datetime.today().weekday()
literal_today = datetime.datetime.now().strftime("%A")
week_number = int(datetime.datetime.today().strftime("%V"))
year = datetime.datetime.today().year

weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday"]

weekday_translation = {
    'monday': 'mandag',
    'tuesday': 'tirsdag',
    'wednesday': 'onsdag',
    'thursday': 'torsdag',
    'friday': 'fredag'
}

week_translation = {
    'mandag': 0,
    'tirsdag': 1,
    'onsdag': 2,
    'torsdag': 3,
    'fredag': 4
}


def get_current_week_menu(data, week, year):
    return next((item for item in data if item.get("week") == week and item.get("year") == year), None)


def _extract_balanced_array(s, start):
    """
    Given a string `s` and the index of an opening '[' at `start`,
    return the substring containing the full balanced JSON array
    (properly skipping brackets that appear inside quoted strings).
    """
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(s)):
        ch = s[i]
        if in_string:
            if escape:
                escape = False
            elif ch == '\\':
                escape = True
            elif ch == '"':
                in_string = False
        else:
            if ch == '"':
                in_string = True
            elif ch == '[':
                depth += 1
            elif ch == ']':
                depth -= 1
                if depth == 0:
                    return s[start:i + 1]
    return None


def _extract_weekly_menus(html):
    """
    Sit's site now runs on Next.js App Router with streaming SSR: instead of
    a single <script id="__NEXT_DATA__"> JSON blob, the page data is spread
    across several <script>self.__next_f.push([1,"..."])</script> calls,
    where the second element of each pushed array is a JS string literal
    containing a chunk of a larger "React Flight" payload.

    We concatenate all those chunks (decoding them like JSON strings, since
    JS string escaping is compatible enough with JSON's), then search the
    combined text for a "weeklyMenus" array whose items look like the actual
    weekly cantina menu (they have "week"/"year" keys) rather than the other
    "weeklyMenus" arrays used for pizza/offer menus elsewhere on the page.
    """
    chunks = re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', html, flags=re.S)
    if not chunks:
        raise RuntimeError("Fant ingen Next.js data-chunks i siden. DOM kan ha endret seg igjen.")

    full = "".join(json.loads('"' + c + '"') for c in chunks)

    for m in re.finditer(r'"weeklyMenus":\[', full):
        arr_text = _extract_balanced_array(full, m.end() - 1)
        if not arr_text:
            continue
        try:
            candidate = json.loads(arr_text)
        except json.JSONDecodeError:
            continue
        if candidate and isinstance(candidate, list) and isinstance(candidate[0], dict) \
                and 'week' in candidate[0] and 'year' in candidate[0]:
            return candidate

    raise RuntimeError("Fant ikke ukemeny-data i sidedata. DOM kan ha endret seg igjen.")


def fetch_menu():
    URL = 'https://www.sit.no/mat-og-drikke/vare-spisesteder/sit-kafe-gjovik'
    user_agent = {'User-Agent': 'Mozilla/5.0(X11; Ubuntu; Linux x86_64; rv:93.0) Gecko/20100101 Firefox/93.0'}
    page = requests.get(URL, headers=user_agent)

    try:
        allMenus = _extract_weekly_menus(page.text)
    except RuntimeError as e:
        print(f"Klarte ikke å hente menyen: {e}")
        return

    week_menu = get_current_week_menu(allMenus, week_number, year)

    if week_menu:
        for day in weekdays:
            if day in week_menu:
                dish_total_string = ''
                for dishes in week_menu[day]:
                    dish = dishes['dish']
                    price = dishes['price']
                    norwegian_day = weekday_translation[day]
                    dish_string = re.sub(r'[\.,]*\s*(fisk|v?ege?tar)\s?(og|eller|\/)\s?(fisk|v?ege?tar)', '', dish, flags=re.I)
                    dish_total_string += f"{dish_string} ({price}) | "
                menu_dict[norwegian_day] = re.sub(r'\s\|\s$', '', dish_total_string)


def get_weekday_menu(weekday):
    try:
        return menu_dict[weekday]
    except KeyError:
        return "Ingen spesifikk rett på menyen i dag, så da blir det overraskelse!"


## Program starts here ##
#########################

if len(sys.argv) > 2:
    print("Feil antall argumenter, din lauk!")
elif len(sys.argv) == 2:
    fetch_menu()
    search = sys.argv[1].lower()
    if search in week_translation.keys():
        print(get_weekday_menu(search))
    elif search == 'meny':
        print("Meny for uke {}, {}".format(week_number, year))
        if (len(menu_dict)) == 0:
            print("Ukens meny har INGEN spesifikke retter! Lottouke!")
        elif (len(menu_dict)) != 5:
            print("Noen av dagene hadde litt mangelfull info, men her er det vi fant:")
        for day, food in menu_dict.items():
            print("{}: {}".format(day.capitalize(), food))
    elif search == 'fisk':
        print("JADA!!!! Det er fisk i dag også!!!")
    else:
        found = False
        for day, food in menu_dict.items():
            if re.search(search, food, flags=re.I):
                _day = day.lower()
                _food = food.lower()
                found = True
                if today <= week_translation[_day]:
                    print("Hurra, de serverer {} på {}!!!".format(_food, _day))
                else:
                    print("Pokker, de hadde {} denne uka, men det var på {}".format(_food, _day))
        if not found:
            print("Pokker, ikkeno {} denne uka :-(".format(search.lower()))
else:
    fetch_menu()
    print("I dag serveres: {}".format(get_weekday_menu(literal_today)))
