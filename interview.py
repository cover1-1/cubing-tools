import requests
import bs4

def print_secret_message(url):
  response = requests.get(url)
  response.raise_for_status()
  soup = bs4.BeautifulSoup(response.text,"html.parser")
  table = soup.find("table")
  if table is None:
    raise ValueError("couldn't find table in doc")
  characters=[]
  for row in table.find_all("tr")[1:]:
    cells = row.find_all(["td", "th"])
    if len(cells) <3:
      continue
    x = int(cells[0].get_text(strip=True))
    char = cells[1].get_text(strip=True)
  
    y = int(cells[2].get_text(strip=True))
    characters.append((char,x,y))
  if not characters:
    return
  max_x = max(x for _, x, _ in characters)
  max_y = max(y for _, _, y in characters)
  grid = [[" " for _ in range(max_x+1)] for _ in range(max_y+1)]
  for char,x,y in characters:
    grid[y][x] = char
  for row in grid:
    print("".join(row))

print_secret_message("https://docs.google.com/document/d/e/2PACX-1vSvM5gDlNvt7npYHhp_XfsJvuntUhq184By5xO_pA4b_gCWeXb6dM6ZxwN8rE6S4ghUsCj2VKR21oEP/pub")
