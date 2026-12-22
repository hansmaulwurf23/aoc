import datetime

begin_time = datetime.datetime.now()

def read_file(file_path):
    recursive, mundane = dict(), dict()
    with open('./code00.txt') as f:
        blocks = f.read().split('\n\n\n')

    for block in blocks:
        name, rec, mun = block.split('\n\n')
        name = name[len('Room "'):][0]
        recursive[name] = rec.split('\n')
        mundane[name] = mun.split('\n')

    return recursive, mundane

recursive, mundane = read_file('./code00.txt')
print(recursive['T'])
print(mundane['T'])
print(datetime.datetime.now() - begin_time)
