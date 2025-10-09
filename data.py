#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import pprint
from datetime import datetime
import re

__package__ = None

def load(filename):
    try:
        with open(filename, 'r') as file:
            data = json.load(file)
        return list(data)   
    except FileNotFoundError:
        print(f"Error: The file '{filename}' was not found.")
    except Exception as e:
        print(f"Error: {e}")

def get_project_count(db):
    count = len(db)
    return count

def get_project(db, id):
    for entry in db:
        if entry["project_id"] == id:
            return entry
            
        
def search(db, sort_by='', sort_order='', techniques=None, search=None, search_fields=None):
    entries = []
    #print(f"sort_by: {sort_by}")
    #print(f"sort_order: {sort_order}")
    #print(f"techs: {techniques}")
    #print(f"search: {search}")
    #print(f"search_fields: {search_fields}")

    if search == None:
        for entry in db:
            #COMPARES SEARCHED TECHNIQUES WITH TECHNIQUES USED IN PROJECT
            if techniques != None:
                if set(techniques).issubset(set(entry["techniques_used"])) == True:
                    entries.append(entry)
            else:
                entries.append(entry)
    else:
        for entry in db:
            if search_fields == "": #IF SEARCH IS EMPTY
                break

            #IF YOU SEARCH FOR SOMETHING
            elif search_fields != None:

                #CHECKS IF SEARCHED 'SEARCH FIELDS' EXIST AS 'SEARCH FIELDS' IN PROJECT
                for search_field in search_fields:

                    #CHECK IF SEARCH FIELD IS IN ENTRY
                    if search_field in str(entry):

                        #IF A SEARCHED 'SEARCH FIELD' IS FOUND
                        if search_field in entry and str(search).casefold() in str(entry[search_field]).casefold():

                            #COMPARES SEARCHED TECHNIQUES WITH TECHNIQUES USED IN PROJECT
                            if techniques != None:
                                if set(techniques).issubset(set(entry["techniques_used"])) == True:
                                    entries.append(entry)
                            else:
                                entries.append(entry)
                    
            else: #IF 'SEARCH FIELD' IS 'NONE'
                
                if search_field in entry and str(search).casefold() in str(entry[search_field]).casefold():                    
                    #COMPARES SEARCHED TECHNIQUES WITH TECHNIQUES USED IN PROJECT
                    if techniques != None:
                        if set(techniques).issubset(set(entry["techniques_used"])) == True:
                            entries.append(entry)
                    else:
                        entries.append(entry)
                        
    sorted_entries = search_sort(entries, sort_by, sort_order)
    return sorted_entries

def search_sort(entries, sort_by, sort_order):
    desc = True#If not descending, is ascending
    if sort_order == "asc":
        desc = False
    
    if sort_by == "start_date" or sort_by == "":
        entries = sorted(
            entries, key=lambda x: datetime.strptime(x['start_date'], '%Y-%m-%d'), reverse=desc)

    elif sort_by == "end_date":
        entries = sorted(
            entries, key=lambda x: datetime.strptime(x['end_date'], '%Y-%m-%d'), reverse=desc)
        
    elif sort_by == "group_size":
        entries = sorted(entries, key=lambda x: x['group_size'], reverse=desc) 
        
    elif sort_by == "course_id":
        entries = sorted(
            entries,
            key=lambda x: (int(x['course_id'][3:])
                           if x['course_id'].startswith("TDP")
                           else float("inf")), reverse=desc)   
        
    elif sort_by == "project_id":
        entries = sorted(entries, key=lambda x: x['project_id'], reverse=desc)



    return entries 
            
def get_techniques(db):
    tech_list = []
    for entry in db:
        for tech in entry["techniques_used"]:
            if not tech in str(tech_list):
                tech_list.append(tech)

    sorted_list = sorted(tech_list)
    return sorted_list

def get_technique_stats(db):
    results = {
        }
    tech_list = get_techniques(db)
    
    for tech in tech_list:
        proj_with_tech = []
        for entry in db:
            if tech in entry["techniques_used"]:
                p_details  = {
                    "id": entry["project_id"],
                    "name": entry["project_name"]
                    }
                proj_with_tech.append(p_details)
                
        thisdict = {tech : proj_with_tech}
        results.update(thisdict)
    return results

def test_run():
    #db = load("data.json")
    #count = get_project_count(db)
    #print(count)
    #print("----------------------------------------------------------")
    #project = get_project(db, 4)
    #print(project)
    #print("----------------------------------------------------------")
    #searched_projects = search(db, "group_size", "", None, None, None)
    #pprint.pp(searched_projects)
    #print("----------------------------------------------------------")
    #tech_list = get_techniques(db)
    #print(tech_list)
    #print("----------------------------------------------------------")
    #stats = get_technique_stats(db)
    



