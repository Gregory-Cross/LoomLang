"""Separate fresh panel: vary admitted input, not written literal operand.
Avoid 310 native images by keeping written literal values fixed 123,0.
"""
import meetings
def draw(i):
 d=meetings.meeting(i+1000)
 d['batch']='e4-meeting-fresh';d['pool']['opLeft']=123
 d['program']['definitions']['d']['sites']['aa']=['literal','opLeft']
 return d
