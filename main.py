import csv
import datetime
import time
import os
import xml.etree.ElementTree as et
from io import TextIOWrapper

testing = False
FILE_NAME = "Z:\\Logging\\export_original.xml"


not_cared = [
    'HKQuantityTypeIdentifierHeight',
    'HKQuantityTypeIdentifierBodyMass',
]

possible_categories = ['HKQuantityTypeIdentifierHeight',
                       'HKQuantityTypeIdentifierBodyMass',
                       'HKQuantityTypeIdentifierHeartRate',
                       'HKQuantityTypeIdentifierOxygenSaturation',
                       'HKQuantityTypeIdentifierRespiratoryRate',
                       'HKQuantityTypeIdentifierStepCount',
                       'HKQuantityTypeIdentifierDistanceWalkingRunning',
                       'HKQuantityTypeIdentifierBasalEnergyBurned',
                       'HKQuantityTypeIdentifierActiveEnergyBurned',
                       'HKQuantityTypeIdentifierFlightsClimbed',
                       'HKQuantityTypeIdentifierAppleExerciseTime',
                       'HKQuantityTypeIdentifierDistanceCycling',
                       'HKQuantityTypeIdentifierRestingHeartRate',
                       'HKQuantityTypeIdentifierVO2Max',
                       'HKQuantityTypeIdentifierWalkingHeartRateAverage',
                       'HKQuantityTypeIdentifierEnvironmentalAudioExposure',
                       'HKQuantityTypeIdentifierHeadphoneAudioExposure',
                       'HKQuantityTypeIdentifierWalkingDoubleSupportPercentage',
                       'HKQuantityTypeIdentifierSixMinuteWalkTestDistance',
                       'HKQuantityTypeIdentifierAppleStandTime',
                       'HKQuantityTypeIdentifierWalkingSpeed',
                       'HKQuantityTypeIdentifierWalkingStepLength',
                       'HKQuantityTypeIdentifierWalkingAsymmetryPercentage',
                       'HKQuantityTypeIdentifierStairAscentSpeed',
                       'HKQuantityTypeIdentifierStairDescentSpeed',
                       'HKDataTypeSleepDurationGoal',
                       'HKQuantityTypeIdentifierAppleWalkingSteadiness',
                       'HKQuantityTypeIdentifierEnvironmentalSoundReduction',
                       'HKQuantityTypeIdentifierTimeInDaylight',
                       'HKQuantityTypeIdentifierPhysicalEffort',
                       'HKCategoryTypeIdentifierSleepAnalysis',
                       'HKCategoryTypeIdentifierAppleStandHour',
                       'HKCategoryTypeIdentifierMindfulSession',
                       'HKCategoryTypeIdentifierHighHeartRateEvent',
                       'HKCategoryTypeIdentifierAbdominalCramps',
                       'HKCategoryTypeIdentifierAudioExposureEvent',
                       'HKCategoryTypeIdentifierHeadphoneAudioExposureEvent',
                       'HKQuantityTypeIdentifierHeartRateVariabilitySDNN']

stripped_attributes = [
    'sourceVersion',
    'device',
    'name',
    'manufacturer',
    'model',
    'hardware',
    'software',
    'creation date',
    'creationDate'
    ]

found_topics = []




def stripElement(element : et.Element):
    try:
        for attribute in stripped_attributes:
            element.attrib.pop(attribute)
    except KeyError:
        pass

# tree = et.parse(FILE_NAME)
# root = tree.getroot()


def formatToFile(child : et.Element, file : TextIOWrapper):
    date = child.attrib.get("startDate")[0:10]
    start_time = child.attrib.get("startDate")[10:]
    end_time = child.attrib.get("endDate")[10:]
    file.write(
        f"{child.attrib.get('type')},{child.attrib.get('unit')},{date},{start_time[:9]},{end_time[:9]},{child.attrib.get('value')}\n")


def createStripped():
    try:
        os.mkdir('output')
    except FileExistsError:
        pass
    with open('output/stripped.csv', 'w') as file:
        file.write('Type,Unit,Date,Start Time,End Time,Value\n')
    with open('output/stripped.csv', 'a',buffering=1024 * 1024) as file:
        for event, child in et.iterparse(FILE_NAME):
            if child.tag == "Record":
                try:
                    type_name = child.attrib.get("type")
                    if type_name in found_topics:
                        stripElement(child)
                    elif child.tag not in not_cared:
                        found_topics.append(type_name)
                        stripElement(child)
                except IndexError as e:
                    print(2, e)
                formatToFile(child, file)

def createIndividual():
    createStripped()
    for category in possible_categories:
        with open(f'output/{category[24:]}.csv', 'w') as file:
            file.write('Type,Unit,Date,StartTime,End Time,Value\n')
    with open('output/stripped.csv', 'r', buffering=1024 * 1024) as file:
        # type : 0, unit : 1, date : 2, start : 3, end : 4, value : 5
        for line_list in file.readlines():
            line_list2 = line_list.split(',')
            if line_list2[0] == "Type":
                continue
            with open(f'output/{line_list2[0][24:]}.csv', 'a') as category_file:
                b = ','.join(line_list2)
                category_file.write(b)




def accumulate(file_path):
    date_dict = {}
    start_times : dict[str, datetime.datetime] = {}
    end_times : dict[str, datetime.datetime] = {}
    start = True
    with open(f'output/{file_path}', 'r') as file:
        for line_raw in file.readlines():
            if start:
                start = False
                continue
            line_list = line_raw.split(',')
            if not date_dict.get(line_list[2]):
                try:
                    date_dict[line_list[2]] = float(line_list[5])
                except: pass
                start_times[line_list[2]] = (datetime.datetime.strptime(line_list[3].strip(), "%H:%M:%S"))

            else:
                date_dict[line_list[2]] += float(line_list[5])
            end_times[line_list[2]] = (datetime.datetime.strptime(line_list[4].strip(),"%H:%M:%S"))
    with open(f'output/{file_path}', 'a', buffering=1024 * 1024) as file:
        for date, value in date_dict.items():
            print(date)
            file.write(f"ACCUMULATED_{file_path[:-4]},,{date},{start_times[date].strftime("%H:%M:%S")},{end_times[date].strftime("%H:%M:%S")},{round(value, 3)}\n")

accumulate('DistanceCycling.csv')