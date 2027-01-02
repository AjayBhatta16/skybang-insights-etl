# Databricks notebook source
# MAGIC %pip install nflreadpy joblib google-cloud-firestore google-auth
# MAGIC %pip install /Volumes/workspace/default/libraries/utils-1.0.41-py3-none-any.whl

import utils.handlers.post_game.process_completed_games as process_completed_games_handler

def process_completed_games():
    # gather data from nflverse
    process_completed_games_handler.run()

process_completed_games()