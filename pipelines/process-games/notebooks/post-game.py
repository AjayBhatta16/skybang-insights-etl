# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.8-py3-none-any.whl

import utils.handlers.post_game.fetch_completed_games as fetch_completed_games_handler
import utils.handlers.post_game.update_firestore as update_firestore_handler

def fetch_completed_games():
    # gather data from nflverse
    fetch_completed_games_handler.run()

def update_firestore():
    # update firestore with finished games
    update_firestore_handler.run()

fetch_completed_games()
update_firestore()