import requests
import datetime
import sys

class SportsMatcher:
    """
    A class to find upcoming matches for sports teams using TheSportsDB API.
    """
    
    def __init__(self, api_key):
        """
        Initializes the matcher with a TheSportsDB API key.
        
        :param api_key: Your personal API key from TheSportsDB.
        """
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("API key is missing or is still the placeholder. Get a key from https://www.thesportsdb.com/api_register.php")
            
        self.api_key = api_key
        self.search_team_url = f"https://www.thesportsdb.com/api/v1/json/{self.api_key}/searchteams.php"
        self.schedule_url = f"https://www.thesportsdb.com/api/v1/json/{self.api_key}/eventsnext.php"

    def get_team_id(self, team_name):
        """
        Searches the API for a team name and returns its ID.
        
        :param team_name: The name of the team to search for (e.g., "Benfica").
        :return: The team ID as a string, or None if not found.
        """
        try:
            response = requests.get(self.search_team_url, params={'t': team_name})
            response.raise_for_status()
            data = response.json()
            
            if data['teams']:
                return data['teams'][0]['idTeam']
            else:
                return None
        except requests.exceptions.RequestException as e:
            print(f"API Error (get_team_id): {e}", file=sys.stderr)
            return None

    def get_next_match(self, team_id):
        """
        Fetches the *next* upcoming match for a given team ID.
        
        :param team_id: The unique ID of the team.
        :return: A dictionary of the match event, or None if no match is found.
        """
        try:
            response = requests.get(self.schedule_url, params={'id': team_id})
            response.raise_for_status()
            data = response.json()
            
            if data['events'] and len(data['events']) > 0:
                return data['events'][0]  # Return the very next match
            else:
                return None
        except requests.exceptions.RequestException as e:
            print(f"API Error (get_next_match): {e}", file=sys.stderr)
            return None

    def find_next_match(self, team_name):
        """
        A helper method that finds a team's ID and then their next match.
        
        :param team_name: The name of the team (e.g., "Arsenal").
        :return: A match event dictionary, or None if not found.
        """
        print(f"Searching for team: {team_name}...")
        team_id = self.get_team_id(team_name)
        
        if not team_id:
            print(f"Sorry, couldn't find a team named '{team_name}'.")
            return None, False # Return (None, False) -> (match, team_was_found)
            
        print(f"Found team ID: {team_id}. Fetching next match...")
        match = self.get_next_match(team_id)
        
        return match, True # Return (match_data or None, True) -> (match, team_was_found)

def run_sports_matcher():
    # !!! IMPORTANT: Replace this with your real API key !!!
    # Get one for free from https://www.thesportsdb.com/api_register.php
    API_KEY = "123"  # <--- Using free test key

    # Check if at least one argument (the team name) was provided
    if len(sys.argv) < 2:
        # Updated usage instructions
        print("Usage: python3 search_match.py \"Team 1\" \"Team 2\" ...")
        print("Example: python3 search_match.py Benfica \"Manchester United\"")
        sys.exit(1) # Exit the script with an error
    
    # Check if API key is still the placeholder
    if API_KEY == "YOUR_API_KEY_HERE":
        print("Error: Please replace 'YOUR_API_KEY_HERE' in search_match.py with your real API key.", file=sys.stderr)
        sys.exit(1)
        
    # --- START OF MODIFIED LOGIC ---
    
    # 1. Create an instance of the class *once*
    try:
        matcher = SportsMatcher(api_key=API_KEY)
    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        sys.exit(1)

    # 2. Get the list of teams from the command-line arguments
    team_names_to_search = sys.argv[1:]

    # 3. Loop over each team name and perform a search
    for i, team_name_input in enumerate(team_names_to_search):
        
        # Add a separator line if this isn't the first team
        if i > 0:
            print("\n" + "="*40 + "\n")
        
        # 4. Use the instance to find the match
        # find_next_match now returns (match, team_found)
        match, team_found = matcher.find_next_match(team_name_input)
        
        # 5. Print the result
        if match:
            # Team was found AND a match was found
            match_date = match['dateEvent']
            match_time = match['strTime']
            match_stadium = match.get('strVenue', 'Unknown Venue') # Use .get() for safety
            print(
                f"{match['strEvent']} ({match['strLeague']})\n"
                f"Date: {match_date} at {match_time}\n"
                f"Venue: {match_stadium}"
            )
        elif team_found:
            # Team was found, but no upcoming match was listed
            print(f"-> No upcoming matches found for '{team_name_input}'.")
        else:
            # Team was not found (error already printed by find_next_match)
            # We can add a small marker
            print(f"-> Search for '{team_name_input}' failed.")



# This code ONLY runs when you execute `python3 search_match.py ...`
if __name__ == "__main__":
    run_sports_matcher()
