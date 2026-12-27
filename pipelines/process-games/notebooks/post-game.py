# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.6-py3-none-any.whl

import utils.handlers.post_game as handlers

def fetch_completed_games():
    # gather data from nflverse
    handlers.fetch_completed_games()

def update_firestore():
    # update firestore with finished games
    handlers.update_firestore()

fetch_completed_games()
update_firestore()