
# Extra attributes 


## Per Building

| |                                     | **who?** | **units**   | **name**                    | **extra info** |
|-|:----------------------------------- |:--------:|:-----------:|:--------------------------- |:-------------- |
| | **Building energy label**           | each LA  | none        | building-energy-label       | A, B, C, etc.  |
|x| **Building foundation**             | each LA  | none        | building-foundation         | ground, load-bearing capacity: classification?  |
| | **Building function**               | each LA  | enum        | building-function           | MR-D1.2.3-4.2: "commercial", "industrial", "office", "public", "residential" | 
| | **Building maximum height allowed** | each LA  | meter       | building-max-height         | |
| | **Building monument status**        | each LA  | boolean     | building-monument           | |
| | **Building ownership**              | each LA  |             | building-ownership          | MR-D1.2.3-5: "corporate real estate owner", "homeowner association",  "housing corporation",  "industrial property owner", "institutional investor", "landlord",  "municipal real estate owner",  "private individual homeowner",  "private project developers", "religious institution"| 
| | **Building type**                   | each LA  | enum        | building-type               | MR-D1.2.3-4.2: "detached", "semi-detached", "terraced", "apartment" |
| | **Building year of construction**   | each LA  | none        | building-year-construction  | |
| | **Elevator presence**               | each LA  | boolean     | building-has-elevator       | |
| | **Rooftop function**                | each LA  | enum        | rooftop-function            | |




## Per neighbourhoods

(these need to be stored per Building, so a GIS might be needed to be used to assign those)

|                                       | **who?** | **mandatory?** | **units** | **name**               | **extra info** | 
|:------------------------------------- |:--------:|:--------------:|:---------:|:----------------------:|:--------------:|
| **Urban district type**               | each LA  | no             | ?         | urban-district-type    | MR-classification D1.2.3 - 6|
| **Zone flood risk-fluvial**           | each LA  | no             | ?         | zone-flooding-fluvial  | | 
| **Zone flood risk-pluvial**           | each LA  | no             | ?         | zone-flooding-pluvial  | | 
| **Zone green corridor**               | each LA  | no             | ?         | zone-green corridor    | |
| **Zone heat stress**                  | each LA  | no             | ?         | zone-heat stress       | | 
| **Zone heritage monument**            | each LA  | no             | boolean   | zone-heritage          | |             
| **Zone noise disturbance**            | each LA  | no             | dB        | zone-noise             | max dB allowed?|
| **Zone public spaces**                | each LA  | no             | ?         | zone-public spaces     | |
