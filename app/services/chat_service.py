import re
from app.models import execute_query

def parse_marathi_query(user_query):
    """
    Process Marathi queries from the Sarpanch and generate insights by running database queries.
    
    Supported Questions & Keywords:
    1. Which ward has the most complaints? (कोणत्या वॉर्डमध्ये सर्वात जास्त तक्रारी आहेत?)
    2. Which schemes have low coverage/enrollment? (कोणत्या योजनांचे कव्हरेज कमी आहे?)
    3. What infrastructure needs urgent attention? (कोणत्या पायाभूत सुविधांकडे तातडीने लक्ष देणे आवश्यक आहे?)
    4. General counters (e.g. total citizens, active issues).
    """
    query_clean = user_query.strip().lower()
    
    # 1. Most complaints per ward query
    # Keywords: 'वॉर्ड' (ward), 'तक्रारी' (complaints), 'सर्वात जास्त' (most)
    if ('तक्रार' in query_clean or 'तक्रारी' in query_clean) and ('वॉर्ड' in query_clean or 'भाग' in query_clean) and ('जास्त' in query_clean or 'अधिक' in query_clean):
        return run_most_complaints_query()
        
    # 2. Scheme coverage query
    # Keywords: 'योजना' (scheme), 'कव्हरेज' (coverage), 'कमी' (low)
    elif ('योजना' in query_clean or 'योजनांचे' in query_clean) and ('कव्हरेज' in query_clean or 'लाभार्थी' in query_clean or 'कमी' in query_clean):
        return run_scheme_coverage_query()
        
    # 3. Infrastructure urgent attention query
    # Keywords: 'पायाभूत' (infrastructure), 'तातडीने' (urgent), 'लक्ष' (attention)
    elif ('पायाभूत' in query_clean or 'सुविधा' in query_clean or 'दुरुस्ती' in query_clean) and ('तातडीने' in query_clean or 'लक्ष' in query_clean or 'खराब' in query_clean):
        return run_urgent_infrastructure_query()
        
    # General queries fallbacks
    elif 'तक्रार' in query_clean or 'तक्रारी' in query_clean:
        # Total complaints count query
        count = execute_query("SELECT COUNT(*) FROM complaints WHERE status != 'Resolved'", fetchone=True)
        total_pending = count[0] if count else 0
        return f"ग्रामपंचायतीमध्ये सध्या एकूण <b>{total_pending}</b> तक्रारी प्रलंबित (Pending/In Progress) आहेत."
        
    elif 'योजना' in query_clean:
        count = execute_query("SELECT COUNT(*) FROM schemes", fetchone=True)
        total_schemes = count[0] if count else 0
        return f"आपल्या ग्रामपंचायतीमध्ये सध्या एकूण <b>{total_schemes}</b> सरकारी कल्याणकारी योजना सक्रिय आहेत."
        
    elif 'पाणी' in query_clean or 'जल' in query_clean:
        # Check water levels
        low_tanks = execute_query("SELECT w.ward_name, ws.current_water_level_liters FROM water_supply ws JOIN wards w ON ws.ward_id = w.id WHERE ws.current_water_level_liters / ws.tank_capacity_liters < 0.3", fetchall=True)
        if low_tanks:
            tank_details = ", ".join([f"{row[0]} ({row[1]}L)" for row in low_tanks])
            return f"पाणी पुरवठा इशारा: खालील वॉर्डांमध्ये पाण्याच्या टाक्यांमधील पातळी ३०% पेक्षा कमी आहे: <b>{tank_details}</b>."
        return "सर्व वॉर्डांमध्ये पाणी पुरवठा पातळी पुरेशी आहे."

    # Return standard greeting / helper guide in Marathi if unmatched
    return (
        "मला दिलगिरी आहे, मला आपला प्रश्न समजला नाही. कृपया खालीलपैकी एक प्रश्न विचारा:<br>"
        "१. <i>कोणत्या वॉर्डमध्ये सर्वात जास्त तक्रारी आहेत?</i><br>"
        "२. <i>कोणत्या योजनांचे कव्हरेज कमी आहे?</i><br>"
        "३. <i>कोणत्या पायाभूत सुविधांकडे तातडीने लक्ष देणे आवश्यक आहे?</i>"
    )

def run_most_complaints_query():
    sql = (
        "SELECT w.ward_name, w.ward_number, COUNT(c.id) as count "
        "FROM complaints c "
        "JOIN citizens cit ON c.citizen_id = cit.id "
        "JOIN wards w ON cit.ward_id = w.id "
        "GROUP BY w.ward_name, w.ward_number "
        "ORDER BY count DESC LIMIT 1"
    )
    result = execute_query(sql, fetchone=True)
    if result:
        w_name, w_num, count = result
        return f"सर्वाधिक तक्रारी वॉर्ड क्रमांक <b>{w_num} ({w_name})</b> मध्ये आहेत. तेथे एकूण <b>{count}</b> तक्रारी दाखल झाल्या आहेत."
    return "सध्या ग्रामपंचायतीत कोणतीही तक्रार नोंदवलेली नाही."

def run_scheme_coverage_query():
    sql = (
        "SELECT s.scheme_name, COUNT(b.id) as enrollment "
        "FROM schemes s "
        "LEFT JOIN beneficiaries b ON s.id = b.scheme_id AND b.application_status = 'Approved' "
        "GROUP BY s.id, s.scheme_name "
        "ORDER BY enrollment ASC"
    )
    results = execute_query(sql, fetchall=True)
    if results:
        details = []
        for r in results:
            details.append(f"<li>{r[0]}: <b>{r[1]} लाभार्थी</b></li>")
        return (
            "योजनांच्या मंजुरीचे (कव्हरेज) विश्लेषण खालीलप्रमाणे आहे:<br>"
            "<ul>" + "".join(details) + "</ul>"
            "सर्वात कमी लाभार्थी असलेली योजना शोधून त्या वॉर्डमध्ये जनजागृती करणे आवश्यक आहे."
        )
    return "योजनांचा कोणताही लाभार्थी डेटा उपलब्ध नाही."

def run_urgent_infrastructure_query():
    # 1. Fetch poor roads (condition score <= 4)
    poor_roads = execute_query("SELECT road_name, condition_score FROM roads WHERE condition_score <= 4", fetchall=True)
    
    # 2. Fetch faulty lights
    faulty_lights = execute_query("SELECT street_light_id, repair_status FROM electricity WHERE status = 'Faulty'", fetchall=True)
    
    # 3. Low water tanks (level < 25%)
    low_water = execute_query(
        "SELECT w.ward_name, (ws.current_water_level_liters/ws.tank_capacity_liters)*100 "
        "FROM water_supply ws JOIN wards w ON ws.ward_id = w.id "
        "WHERE (ws.current_water_level_liters/ws.tank_capacity_liters) < 0.25", fetchall=True
    )
    
    findings = []
    if poor_roads:
        roads_desc = ", ".join([f"{r[0]} (दर्जा: {r[1]}/10)" for r in poor_roads])
        findings.append(f"<li><b>रस्ते दुरुस्ती</b>: {roads_desc}</li>")
    if faulty_lights:
        lights_desc = ", ".join([f"{l[0]} ({l[1]})" for l in faulty_lights])
        findings.append(f"<li><b>बंद पथदिवे</b>: {lights_desc}</li>")
    if low_water:
        water_desc = ", ".join([f"{w[0]} वॉर्ड ({round(w[1], 1)}% पाणी शिल्लक)" for w in low_water])
        findings.append(f"<li><b>जल पातळी इशारा</b>: {water_desc}</li>")
        
    if findings:
        return (
            "खालील पायाभूत सुविधांकडे तातडीने लक्ष देणे आवश्यक आहे:<br>"
            "<ul>" + "".join(findings) + "</ul>"
            "कृपया वॉर्ड ग्रामसेवकांशी संपर्क साधून दुरुस्तीचे बजेट मंजूर करावे."
        )
        
    return "सर्व पायाभूत सुविधा (रस्ते, पथदिवे, पाणी साठे) सध्या उत्तम स्थितीत आहेत."
