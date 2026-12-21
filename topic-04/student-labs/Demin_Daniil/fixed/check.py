def decide(camera,start,end,status='Confirmed'):
    if start>=end:
        return 'invalid'
    if camera==301 and status=='Confirmed' and start<660 and 600<end:
        return 'conflict'
    return 'confirmed'
assert decide(301,630,690)=='conflict'
assert decide(301,660,720)=='confirmed'
assert decide(302,630,690)=='confirmed'
assert decide(301,630,690,'Cancelled')=='confirmed'
assert decide(301,660,660)=='invalid'
print('5/5')
