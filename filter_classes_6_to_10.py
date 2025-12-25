"""
Filter JSON data to keep only classes 6-10
Removes all data for classes outside the 6-10 range
"""

import json
import sys

def filter_classes_6_to_10(input_file, output_file=None):
    """
    Filter JSON data to keep only classes 6-10
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output JSON file (optional, defaults to input_file_filtered.json)
    """
    
    print(f"📖 Reading file: {input_file}")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return
    
    print(f"✅ File loaded successfully")
    
    # Determine the structure and filter
    filtered_data = filter_data(data)
    
    # Set output file name
    if output_file is None:
        output_file = input_file.replace('.json', '_filtered.json')
    
    # Save filtered data
    print(f"\n💾 Saving filtered data to: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(filtered_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Done! Filtered data saved.")
    print(f"\n📊 Summary:")
    print(f"   Output file: {output_file}")
    

def filter_data(data):
    """Filter data based on structure"""
    
    # Case 1: Data is a list of objects with 'grade' or 'class' field
    if isinstance(data, list):
        print(f"📋 Detected list with {len(data)} items")
        filtered = []
        for item in data:
            grade = get_grade(item)
            if grade and 6 <= grade <= 10:
                filtered.append(item)
        print(f"✂️  Filtered to {len(filtered)} items (classes 6-10 only)")
        return filtered
    
    # Case 2: Data is a dict with 'classes' or similar key
    elif isinstance(data, dict):
        filtered = data.copy()
        
        # Check for common keys
        for key in ['classes', 'grades', 'data', 'content']:
            if key in data and isinstance(data[key], list):
                print(f"📋 Found '{key}' with {len(data[key])} items")
                filtered_items = []
                for item in data[key]:
                    grade = get_grade(item)
                    if grade and 6 <= grade <= 10:
                        filtered_items.append(item)
                        print(f"   ✓ Keeping: Class {grade}")
                    elif grade:
                        print(f"   ✗ Removing: Class {grade}")
                
                filtered[key] = filtered_items
                print(f"✂️  Filtered '{key}' to {len(filtered_items)} items")
        
        # Also check top-level grade/class fields
        if 'grade' in data or 'class' in data:
            grade = get_grade(data)
            if grade and not (6 <= grade <= 10):
                print(f"⚠️  Warning: Top-level grade {grade} is outside 6-10 range")
        
        return filtered
    
    else:
        print("⚠️  Unknown data structure, returning as-is")
        return data


def get_grade(item):
    """Extract grade/class number from an item"""
    if isinstance(item, dict):
        # Check common field names
        for field in ['grade', 'class', 'class_number', 'grade_level', 'level']:
            if field in item:
                try:
                    return int(item[field])
                except (ValueError, TypeError):
                    pass
        
        # Check in nested 'metadata' or 'info'
        for meta_field in ['metadata', 'info', 'details']:
            if meta_field in item and isinstance(item[meta_field], dict):
                for field in ['grade', 'class', 'class_number']:
                    if field in item[meta_field]:
                        try:
                            return int(item[meta_field][field])
                        except (ValueError, TypeError):
                            pass
    
    return None


def main():
    """Main function"""
    print("""
╔════════════════════════════════════════════════════════════╗
║   Filter JSON Data - Keep Only Classes 6-10               ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python filter_classes_6_to_10.py <input_file.json> [output_file.json]")
        print("\nOr enter the file path now:")
        input_file = input("Input file path: ").strip().strip('"')
    else:
        input_file = sys.argv[1]
    
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Filter the data
    filter_classes_6_to_10(input_file, output_file)
    
    print("\n✅ Process complete!")


if __name__ == "__main__":
    main()
