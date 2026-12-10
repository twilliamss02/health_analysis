import csv
import datetime
import time
import xml.etree.ElementTree as et
from io import TextIOWrapper

testing = False
FILE_NAME = "export_original.xml"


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


createIndividual()