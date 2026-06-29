#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Oct 27 00:12:45 2021

@author: ngandoanh
"""

#general approach: when the passengers arrive at the airport,  they will queue in 1 line to get ID check at several desks
#passengers then queue in the shortest queues to get personal scan.
#code summary: 
    #1 define how long passengers need to get ID checked (waiting time to reach the ID check table, and checking time)
    #2 define how long passengers need to get personal scanned (waiting time to reach the personal scan area, and scanning time)
    #3 simulate the model with different number of checkers and scanners.
    # This simulation will run 1440 minutes = 24 hours * 60 mins (because the airport runs 24 hours)
#result summary:
    #1: I realized that the larger the difference between the number of checkers and scanners, the longer the queue. This is understandable because the difference will create a bottle neck, and with 1440 simulation time, the buildup waiting time will get larger.
    #2: Optimal number I found: 38 checkers (constant 0.75), 38 scanners (unif(0.5,1))
    #3: The above number have been testest, if you run the simulation several times, the Average wait time will be around 11~ 15 mins
    #4: If the number number of checkers and scanners get larger, the waiting time will significant decreases and vice versa.
    

import random

import simpy
from statistics import mean



total_guests = 0

idcheck_times = []
scan_times = []
wait_times = []
NUM_REPL = 1

class waiting(object):
    def __init__(self, env1, num_checkers, check_rate, num_scan, scan_rate):
        self.env1 = env1
        self.num_checkers = num_checkers
        self.check_rate = check_rate
        self.num_scan = num_scan
        self.scan_rate = scan_rate
        
        #create queues via simpy resource
        #single ID check queue, multiple personal scan queues
        self.checkers = simpy.Resource(env1, self.num_checkers) #one resource for all checkers
        self.scanners = [] #empty array, one resource for each scanner (n-queues)
        for i in range(self.num_scan):
            self.scanners.append(simpy.Resource(env1, 1)) #for each scanner, add a single resource
        #create some functions to handle our processes, namely the ID check process and personal scan process
    def check_id(self, person):
        #constant
        yield self.env1.timeout(0.75)
    #personal scan process
    def scan_person(self, person):
        yield self.env1.timeout(random.uniform(self.scan_rate[0],self.scan_rate[1]))


#function how passenger moves through the system
def passenger(env, name, guest):
    global wait_time
    global idcheck_time
    global scan_time
    
    #calculate metrics that we want to track
    
    ta = env1.now #note the time the passenger arrives
    tw_check = 0 #wait time for ID check
    tva_check = 0 #time spent getting checked
    tw_scan = 0 #wait time for personal scan
    tva_scan = 0 #time spent getting scanned
    
    #Function to calculate how passenger goes through the single queue for ID check
    with guest.checkers.request() as request:
        #request a ID-check
        yield request
        #note the start time
        ts = env1.now
        #wait time = start time - arrival time
        tw_check = ts - ta
        #check the ID
        yield env1.process(guest.check_id(name))
        #save the time spent for checkking
        tva_check = env1.now - ts
    ta_scan = env1.now
    
    
    #Function to calculate how passengers randomly get assigned to one of the scan queues and how long does it take to reach the scan area and get scanned
    scan_queue = random.randint(0, guest.num_scan-1)
    with guest.scanners[scan_queue].request() as request:
        yield request
        ts = env1.now
        tw_scan = ts - ta_scan
        yield env1.process(guest.scan_person(name))
        tva_scan = env1.now - ts
    #passengers finished checking now, but we want to save some metrics before they leave
    idcheck_times.append([tw_check, tva_check])
    scan_times.append([tw_scan, tva_scan])
    wait_times.append(env1.now - ta)
    
#Below function is to count total number of guests passed through checking and scanning process during 1 simulation (24 hours)

def pass_arrive(env1, guest, arr_rate):
    #globals
    global total_guests
    
    #internal tracker for each replication
    num_guests = 0
    while True:
        #simulate arrive time
        yield env1.timeout(random.expovariate(arr_rate))
        #increment the number of guests
        num_guests += 1
        total_guests += 1
        
        #after simulating the arrival time, create a guest using Simpy process
        env1.process(passenger(env1, f'passenger {num_guests}', guest))
        
#run a single simulation:

    #create a simpy environment
env1 = simpy.Environment()
    
#RUN SIMULATION WITH 38 CHECKERS AND 38 SCANNERS TO SERVE ~70K PASSENGERS IN 24 HOURS
    
    #create 38 checkers (constant 0.75), 38 scanners (unif(0.5,1))
guest= waiting(env1, 38, 0.75, 38, [0.5, 1])
    #arrival rate 50/min 
env1.process(pass_arrive(env1, guest, 50))
    #run the simulation for 24 hours
env1.run(24*60)
    
    # Print some stats
   
print(f'Average number of guests {total_guests/NUM_REPL}')
avg_check_wait = mean(list(zip(*idcheck_times))[0])
avg_check_time = mean(list(zip(*idcheck_times))[1])
avg_scan_wait = mean(list(zip(*scan_times))[0])
avg_scan_time = mean(list(zip(*scan_times))[1])
avg_sys_time = mean(wait_times)
avg_wait_time = avg_check_wait + avg_scan_wait
avg_wait_time_2 = avg_sys_time - avg_check_time - avg_scan_time
print(f'Average check wait time {avg_check_wait}')
print(f'Average check time {avg_check_time}')
print(f'Average scan wait time {avg_scan_wait}')
print(f'Average scan time {avg_scan_time}')
print(f'Avereage time at queue {avg_sys_time}')
print(f'Average wait time {avg_wait_time}')
print(f'Average wait (alternate calc) {avg_wait_time_2}')
print("---------------")    
    



