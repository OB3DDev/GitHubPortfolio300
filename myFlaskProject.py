from flask import Flask, render_template, request
import html
import data as db
from datetime import datetime
import traceback
# source ~/python/myvenv/bin/activate

app = Flask(__name__)


def get_lp(projects):
    for p in projects: #Loops through all projects
        p["start_date_obj"] = datetime.strptime(p["start_date"], "%Y-%m-%d") #Fins the projects start date and converts it into a form of value which can be compared to other values like int
    
    projects.sort(key=lambda p: p["start_date"], reverse=True) #Sorts the list of projects from lowest date to highest date then flips that list putting the latest project at index 0

    # Get latest project (the first one after sorting)
    latest_project = projects[0]
    return latest_project

def get_search_fields():
    projects = db.load("data.json")
    project = get_lp(projects)  # HÃ¤mtar dict eller liknande
    excluded_keys = [
        'big_image', 'small_image', 'Lulz_Had', 
        'Start_Date_Obj', 'External_link', 
        'Long_Description', 'Short_Description'
    ]

    search_fields = []
    for key in project:
        if key not in excluded_keys:
            search_fields.append(key)

    return search_fields
    

@app.route('/')
def home():
    projects = db.load("data.json") #Loads data file (data.json)

    latest_project = get_lp(projects) #Grabs the latest project

    #Renders the index.html file in templates and returns projects as list and latest_project as dict
    return render_template('index.html', projects=projects, latest_project=latest_project) 

@app.route('/index') #Same as '/'
def index():
    projects = db.load("data.json")

    latest_project = get_lp(projects)
    return render_template('index.html', projects=projects, latest_project=latest_project)

@app.route('/list', methods=['GET', 'POST'])
def list():
    try:
        #Gets project data from json file
        projects = db.load("data.json")
        #Gets data from data.py 
        project_count = db.get_project_count(projects) 
        techs = db.get_techniques(projects)
        # gets users selections from website 
        user_search = request.args.get("search", "")
        search_term = user_search if user_search != "" else None # checks if user writes something or return None for db to work
        selected_field = request.args.getlist("search_field") # saves users choise
        all_fields = selected_field
        if not all_fields: #if all fields are empty then search through every selecabel fields
            all_fields = ['project_name', 'course_name', 'start_date', 'end_date', 'group_size', 'academic_credits', 'techniques_used', 'course_id', 'project_id','long_description']
        
        selected_tech = request.args.get("checked")
        techniques = [selected_tech] if selected_tech else None

        get_sort_by = request.args.get("sort_by")
        sort_by = get_sort_by  if get_sort_by  is not None else 'start_date'

        sort_order = request.args.get("sort_order") or "asc" # sets sort order to users chosie otherwise default to asc
        print("Method:", request.method)
        print("runnign search")
        #gets the projects from db 
        sorted_projects = db.search(
            projects,
            sort_by=sort_by,
            sort_order=sort_order,
            techniques=techniques,
            search=search_term,
            search_fields=all_fields 
        )
        unique_project_id ={} # used to check for duplicated projects
        unique_projects = [] # saves non duplicated projects
        for p in sorted_projects:
            p_id = p['project_id']
            if p_id not in unique_project_id:
                unique_projects.append(p)
                unique_project_id[p_id] = ''

        print(request.method, request.url, request.args)
        #returns users choise to website 
        return render_template( 
            'list.html',
            projects=unique_projects,
            techs=techs,
            searched_techs=[selected_tech] if selected_tech else [],
            search_term=user_search,
            sort_by=sort_by,
            sort_order=sort_order,
            selected_field=selected_field,
            
        )

    except Exception as e:
        traceback.print_exc() 
        return f"Error: {e}", 500

@app.route('/techniques', methods=['GET', 'POST']) #Incorporates methods 'GET' and 'POST'
def techniques():
    projects = db.load("data.json") #Loads data file (data.json)
    techs = db.get_techniques(projects) #Finds all techniques used in all projects
    tech_stats = db.get_technique_stats(projects) #Finds which techniques have been used in which projects
    searched_techs = request.args.getlist('checked') #Gets selected techniques from the query parameters (checks for name="checked")

    # Collect all matching projects from checked techniques
    if searched_techs:
        found_projects = [
            p for p in projects
            if all(tech in p.get("techniques_used", []) for tech in searched_techs) #If project contains all checked techs, add to list found_projects
        ]
    else:
        found_projects = projects #If none are checked, all projects are returned

    return render_template( #Returns variables like techs and searched_techs to be used in the HTML file
        'techniques.html',
        projects=found_projects,
        techs=techs,
        searched_techs=searched_techs
    )


@app.route('/project/<int:p_id>')#Has a extended route with a 'int:p_id' (project ID) for rendering the wanted project
def project(p_id):
    projects = db.load("data.json") #Load data file (data.json)

    selected_p = {} #Make empty dict (is going to be replaced by the chosen project)

    for p in projects: #Loops through project list
        if p["project_id"] == p_id: #If a project matches the posted project ID from the HTML file means we've found a match
            selected_p = p #Change dict to project
            break #Break so that it doesn't change
        else:
            selected_p = None #If no matching ID's are found, selected_p = None

    if selected_p == None: #If no matches were found, return error message with link back to index.html
        return """
        <h2>Error: Project not found (404)</h2>
        <p>The project you are looking for does not exist.</p>
        <a href='/index'>Back to Home</a>
        """, 404

    return render_template('project.html', project=selected_p)
    

if __name__ == '__main__':
    app.run(debug=True)
