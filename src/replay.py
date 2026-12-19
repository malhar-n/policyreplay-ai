incidents = [
    {"id": "INC001", "escalation_time": 20},
    {"id": "INC002", "escalation_time": 45},
    {"id": "INC003", "escalation_time": 70},
    {"id": "INC004", "escalation_time": 25},
    {"id": "INC005", "escalation_time": 50}
]

old_threshold = 60
new_threshold = 30

old_compliant = 0
new_compliant = 0
newly_non_compliant = 0

for incident in incidents:
    if(incident["escalation_time"]<=old_threshold):
        print("Incident id",incident["id"],"satisfies old threshold policy")
        old_compliant+=1
    if(incident["escalation_time"]<=new_threshold):
        print("Incident id",incident["id"],"satisfies new threshold policy")
        new_compliant+=1

    if(incident["escalation_time"]<=old_threshold and incident["escalation_time"]>new_threshold):
        newly_non_compliant+=1
        print("Incident id",incident["id"],"is newly non compliant")


print('Number of old compliant policies:',old_compliant)
print('Number of new compliant policies:',new_compliant)
print('Number of newly non compliant policies:',newly_non_compliant)

total = len(incidents)

print("Total incidents:", total)
print("Old compliance rate:", old_compliant / total * 100, "%")
print("New compliance rate:", new_compliant / total * 100, "%")