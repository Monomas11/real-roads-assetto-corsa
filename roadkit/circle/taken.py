import sys; sys.path.insert(0,'circle'); from sec import *; mark([OUT+NAME+'_%s.kn5'%k for k in('houses','near','far','rails','special','more') if os.path.exists(OUT+NAME+'_%s.kn5'%k)])
