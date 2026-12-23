# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.1-py3-none-any.whl

def fetch_completed_games():
    # gather data from nflverse
    pass

def update_firestore():
    # update firestore with finished games
    pass

fetch_completed_games()
update_firestore()