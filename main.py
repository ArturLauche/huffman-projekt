import heapq 

def komprimieren(text):
    # main Funktion
    
    
def _haeufigkeiten(text):
    anzahl = {}
    for zeichen in text:
        if zeichen in anzahl:
            anzahl[zeichen] += 1
        else:
            anzahl[zeichen] = 1
    return anzahl
    