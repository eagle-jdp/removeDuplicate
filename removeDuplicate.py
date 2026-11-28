import sys
import argparse
import configparser
import logging
import os

import pandas as pd 
import numpy as np
from datetime import datetime, date, time

def remove_Duplicates(options):
    print("Entered in to remove_Duplicates function......!",options)
    # Get logging mode
    loglevel = options.mode
    # Create and configure logger
    logging.basicConfig(filename=os.path.join(
        os.path.basename(options.LogFile)),format="%(asctime)s %(message)s",
        filemode="w")
    # Creating an object
    logger=logging.getLogger()
    # Set logging
    numeric_level = getattr(logging, loglevel.upper(),None)
    if not isinstance(numeric_level, int):
        raise ValueError("Invalid log level: %s" % loglevel)
    logger.setLevel(numeric_level)

    log_data = ""
    if not os.path.exists("output"):
        os.mkdir("output")


    for inputfile_name in os.listdir(options.dirFiles):

        # Instrument code = file name up to the first "_" (e.g. CHF_predictions.csv -> CHF)
        contract_prefix = os.path.splitext(os.path.basename(inputfile_name))[0].split("_")[0]
        log_data += " \n \n *************Duplicate, Weekend and missing records for Instrument "+contract_prefix+" ****************** \n"
        print(" \n Current running instrument......... ",contract_prefix)
        input_data_file = os.path.join(options.dirFiles, inputfile_name)
        input_readed_data = pd.read_csv(input_data_file)

        # Locate the date column case-insensitively ("Date", "date", "DATE" ...).
        # The original column name is kept in the output file.
        date_col = next((c for c in input_readed_data.columns
                         if str(c).strip().lower() == "date"), None)
        if date_col is None:
            msg = "Skipping " + inputfile_name + ": no 'Date' column found."
            print(" " + msg)
            log_data += msg + " \n"
            continue

        # *********** Removing duplicate data from dataframe. ***************
        log_data += str(input_readed_data[input_readed_data.duplicated([date_col],keep='first')])
        no_duplicate_data = input_readed_data.drop_duplicates(subset=[date_col])

        # *********** Removing weekend data from dataframe. ***************
        no_duplicate_data["weekday"] = pd.to_datetime(no_duplicate_data[date_col]).dt.dayofweek
        log_data += str(no_duplicate_data.loc[no_duplicate_data["weekday"] > 4][date_col])
        no_weekend_data = no_duplicate_data.drop(no_duplicate_data.loc[no_duplicate_data["weekday"] > 4].index)
        no_weekend_data = no_weekend_data.reset_index()
        no_weekend_data["ID"] = no_weekend_data.index +1
        #R no_weekend_data["no_of_days"] = np.NaN
        no_weekend_data["no_of_days"] = np.nan 

        # *********** Storing missed data in to log file. ***************

        for i in range(len(no_weekend_data)):
            #sys.exit(0)
            if(i == 0):
                no_weekend_data.loc[i,"no_of_days"] = 0
            else:
                no_weekend_data.loc[i,"no_of_days"] = (pd.to_datetime(no_weekend_data.loc[i,date_col]) - pd.to_datetime(no_weekend_data.loc[i-1,date_col]))
                no_weekend_data.loc[i,"no_of_days"] = no_weekend_data.loc[i,"no_of_days"] / pd.to_timedelta(1, unit='D')

            if(no_weekend_data.loc[i,"no_of_days"] > 4):
                log_data += "Missing records between: "+str(no_weekend_data.loc[i-1,date_col])+" to "+str(no_weekend_data.loc[i,date_col])+" --> "+str(no_weekend_data.loc[i,"no_of_days"]-1)+" Records \n "


        #print("WEEEKDAYYYYYYYYYYY..............",no_weekend_data )

        #logging.info(log_data)
        no_weekend_data.to_csv(os.path.join("output", inputfile_name),index=False)
        #sys.exit(0)
        # print("*********** Removed all the duplicate records successfully. Please check log file **********")


    logging.info(log_data)
    logging.info("*********** The log of all above records are deleted in resultent file *******************")
    print("*********** Removed all the duplicate and weekend records successfully. Please check log file **********")


if __name__=="__main__":
    optparse = argparse.ArgumentParser("EEAutomation")
    optparse.add_argument("dirFiles",type=str, help="Location of the input directory")
    #optparse.add_argument("targetFolder",type=str, help="Location of the target directory")
    optparse.add_argument("LogFile",type=str, help="Date of the required record")

    optparse.add_argument("-m","--mode",choices=["info","warn","error"],
    default="info",help="Set run mode as either info warn or error")
    
    optp = optparse.parse_args()
    print("Copy records script is initiated...! \n ")
    #sys.exit(0)

    remove_Duplicates(optp)