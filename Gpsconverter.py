from geopy.geocoders import Nominatim


def geo_converter(place_name):

    geolocator = Nominatim(user_agent="geoapi")
    location = geolocator.geocode(place_name)
    if location:
        return [location.latitude,location.longitude]
                
            
            

#refered in "IIT MADRAS BS DEGREE"  Youtube channel

